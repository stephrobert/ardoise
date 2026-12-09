#!/usr/bin/env python3
"""Joue chaque lab du catalogue de bout en bout et dit lesquels passent.

Pour chaque lab : préparation, vérification avant (le score doit être inférieur
à 100), gestes de l'apprenant, vérification après (100 attendu), nettoyage.

    python3 scripts/tester-les-labs.py                 # tous les labs
    python3 scripts/tester-les-labs.py docker-         # ceux dont le nom commence ainsi
    python3 scripts/tester-les-labs.py --liste         # la liste, sans rien jouer

ATTENTION : ce fichier contient les réponses de tous les labs.

Le script agit sur le poste où il tourne : il crée et supprime les conteneurs,
volumes, réseaux et clusters kind des labs. La progression (.dsoxlab.db) est
remise dans son état d'avant à la fin.
"""

# Les commandes des gestes sont écrites en entier, et les outils sont cherchés
# dans le PATH du poste qui joue les labs.
# ruff: noqa: E501, S603, S607

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]

N29 = "nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea"
N30 = "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb"
LECON = "nginx:1.30@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb"
ALPINE = "alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf"
BUSYBOX = "busybox:1.37@sha256:bdf57e528e45e4433820e045b29b4597825a1c9e38353532d90a01445013f82e"
NOEUD = "kindest/node:v1.37.0@sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5"


def manifeste(*, image: str = N29, replicas: int = 3, config: bool = False, readiness: int = 0,
              liveness: int = 0, selecteur: str = "vitrine", message: str = "Bienvenue", service: bool = True) -> str:
    """Un état d'app.yaml de la vitrine."""
    texte = f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: vitrine
spec:
  replicas: {replicas}
  selector:
    matchLabels:
      app: vitrine
  template:
    metadata:
      labels:
        app: vitrine
    spec:
      containers:
        - name: web
          image: {image}
          ports:
            - containerPort: 80
"""
    if config:
        texte += """          env:
            - name: MESSAGE
              valueFrom:
                configMapKeyRef:
                  name: vitrine-page
                  key: message
          volumeMounts:
            - name: page
              mountPath: /usr/share/nginx/html
"""
    for sonde, port in (("readinessProbe", readiness), ("livenessProbe", liveness)):
        if port:
            texte += f"          {sonde}:\n            httpGet:\n              path: /\n              port: {port}\n"
    if config:
        texte += "      volumes:\n        - name: page\n          configMap:\n            name: vitrine-page\n"
    if service:
        texte += f"""---
apiVersion: v1
kind: Service
metadata:
  name: vitrine
spec:
  selector:
    app: {selecteur}
  ports:
    - port: 80
      targetPort: 80
  type: ClusterIP
"""
    if config:
        texte += f"""---
apiVersion: v1
kind: ConfigMap
metadata:
  name: vitrine-page
data:
  index.html: |
    <h1>{message}</h1>
  message: {message}
"""
    return texte


SAINE = {"config": True, "readiness": 80, "liveness": 80}
ETATS = {
    "service": manifeste(),
    "casse": manifeste(selecteur="vitrne"),
    "config": manifeste(config=True),
    "bonjour": manifeste(config=True, message="Bonjour"),
    "ready": manifeste(config=True, readiness=80),
    "ready-casse": manifeste(config=True, readiness=8080),
    "complet": manifeste(**SAINE),
    "live-casse": manifeste(config=True, readiness=80, liveness=8080),
    "v2": manifeste(image=N30, **SAINE),
    "panne": manifeste(image="nginx:1.30.5@sha256:" + "0" * 64, **SAINE),
}

# Fonctions communes à tous les gestes.
PRELUDE = f"""set -e
N29={N29}
N30={N30}
LECON={LECON}
ALPINE={ALPINE}
poser() {{ cp "$ETAPES/$1.yaml" app.yaml; kubectl apply -f app.yaml; }}
roule() {{ kubectl rollout status deployment/vitrine --timeout=180s; sleep 5; }}
passage() {{ kubectl port-forward "$@" >/dev/null 2>&1 & PASSAGE=$!; sleep 3; }}
fin_passage() {{ kill "$PASSAGE"; wait "$PASSAGE" 2>/dev/null || true; }}
"""

GESTES: dict[str, str] = {
    "docker-premier-conteneur": """
docker run -d --name premier lab-base:1.0 sh -c 'echo premier-est-la; sleep infinity'
docker stop accueil
docker rm rebut
""",
    "docker-cycle-de-vie": """
docker start dormeur
docker pause actif
docker run --name sortie lab-cycle:1.0 sh -c 'exit 42' || true
""",
    "docker-garder-ses-donnees": """
docker run -d --name registre -v lab-registre:/donnees $ALPINE sleep infinity
docker rm -f brouillon
""",
    "docker-publier-un-port": """
docker run -d --name guichet -p 8111:80 $N30
docker run -d --name reserve $N30
docker rm -f caisse
docker run -d --name caisse -p 127.0.0.1:8112:80 $N30
sleep 3
""",
    "docker-inspecter-un-conteneur": """
jeton=$(docker logs greffier 2>&1 | grep -i -E 'jeton|token' | head -1 | grep -oE '[A-Za-z0-9-]+$')
adresse=$(docker inspect greffier --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
port=$(docker port greffier 80 | head -1 | grep -oE '[0-9]+$')
printf 'jeton=%s\\nadresse=%s\\nport=%s\\n' "$jeton" "$adresse" "$port" > reponses.txt
docker cp greffier:/var/log/greffier/trace.log trace.log
""",
    "docker-configurer-un-conteneur": """
mkdir -p page
echo '<h1>Guichet ouvert</h1>' > page/index.html
docker run -d --name affiche -p 8211:80 -e SERVICE=guichet -v ./page:/usr/share/nginx/html:ro $N30
sleep 3
""",
    "docker-image-tag-et-digest": """
docker run -d --name fige $N29
docker tag $N30 lab-web:stable
for nom in rose lune; do
  cible=$(docker port $nom 80 | head -1)
  if curl -sI "http://$cible" | grep -q 1.29.8; then ancien=$nom; fi
done
printf 'ancien=%s\\nversion=1.29.8\\n' "$ancien" > reponses.txt
""",
    "docker-construire-une-image": """
echo '<h1>Livraison prete</h1>' > index.html
printf 'FROM %s\\nCOPY index.html /usr/share/nginx/html/index.html\\n' "$N30" > Dockerfile
docker build -q -t lab-livre:1.0 .
docker run -d --name livre -p 8511:80 lab-livre:1.0
sleep 3
""",
    "docker-challenge-vitrine": """
mkdir -p page
echo '<h1>La vitrine est ouverte</h1>' > page/index.html
docker run -d --name etal -p 8401:80 -v ./page:/usr/share/nginx/html:ro -v etal-donnees:/donnees $N30
touch ouvert
docker cp ouvert comptoir:/srv/ouvert
docker start comptoir
echo 'cause=le fichier /srv/ouvert manquait' > reponses.txt
sleep 3
""",
    "docker-reseau-dedie": """
docker network create lab-reseau
docker network connect lab-reseau annuaire
docker network connect lab-reseau visiteur
docker run -d --name neuf --network lab-reseau $ALPINE sleep infinity
""",
    "docker-premiere-stack-compose": """
mkdir -p page
echo '<h1>Stack en service</h1>' > page/index.html
cat > compose.yaml <<EOF
name: lab-stack
services:
  web:
    image: $N30
    ports:
      - "127.0.0.1:8611:80"
    volumes:
      - ./page:/usr/share/nginx/html:ro
  client:
    image: $ALPINE
    command: sleep infinity
EOF
docker compose up -d
sleep 3
""",
    "vitrine-premier-contact": """
kubectl get nodes > noeuds.txt
docker ps > conteneurs.txt
kubectl get pods -n kube-system > systeme.txt
""",
    "vitrine-pod-seul": """
kubectl run vitrine --image=$N29
kubectl wait --for=condition=Ready pod/vitrine --timeout=180s
kubectl get pods -o wide > pod.txt
kubectl delete pod vitrine
""",
    "vitrine-deployment": """
kubectl apply -f app.yaml
roule
kubectl delete "$(kubectl get pods -o name | head -1)"
roule
kubectl scale deployment vitrine --replicas=5
kubectl apply -f app.yaml
roule
""",
    "vitrine-service-et-port-forward": """
poser service
roule
poser casse
sleep 5
kubectl get endpointslices > casse.txt
poser service
sleep 5
passage svc/vitrine 8080:80
curl -sI http://localhost:8080 > reponse.txt
fin_passage
""",
    "vitrine-configmap-et-secret": """
poser config
roule
poser bonjour
passage svc/vitrine 8080:80
for essai in $(seq 1 90); do
  if curl -s http://localhost:8080 | grep -q Bonjour; then break; fi
  sleep 2
done
curl -s http://localhost:8080 > page.txt
fin_passage
kubectl exec deploy/vitrine -- printenv MESSAGE > avant.txt
kubectl rollout restart deployment/vitrine
roule
sleep 20
kubectl exec deploy/vitrine -- printenv MESSAGE > apres.txt
kubectl create secret generic vitrine-acces --from-literal=motdepasse=valeur-factice
kubectl get secret vitrine-acces -o 'jsonpath={.data.motdepasse}' | base64 -d > secret.txt
""",
    "vitrine-probes": """
poser ready
roule
poser ready-casse
sleep 40
kubectl get pods > readiness.txt
poser complet
roule
poser live-casse
sleep 60
kubectl get pods > liveness.txt
poser complet
roule
""",
    "vitrine-rolling-update-et-retour": """
poser v2
roule
sleep 15
passage svc/vitrine 8080:80
curl -sI http://localhost:8080 > reponse.txt
fin_passage
poser panne
sleep 60
kubectl get pods > panne.txt
poser v2
roule
""",
    "vitrine-helm-chart-et-rendu": """
sed -i -e 's/<h1>Bienvenue<\\/h1>/<h1>{{ .Values.message }}<\\/h1>/' \\
  -e 's/^  message: Bienvenue/  message: {{ .Values.message }}/' \\
  -e 's/replicas: 3/replicas: {{ .Values.replicas }}/' \\
  -e 's/image: nginx.*/image: {{ .Values.image }}/' vitrine/templates/app.yaml
helm template vitrine ./vitrine -f vitrine/values-prod.yaml > rendu.yaml
""",
    "vitrine-helm-release-par-environnement": """
helm install vitrine-recette ./vitrine -n recette --create-namespace -f vitrine/values-recette.yaml --wait
helm install vitrine-prod ./vitrine -n prod --create-namespace -f vitrine/values-prod.yaml --wait
passage -n recette svc/vitrine 8080:80
curl -s http://localhost:8080 > recette.txt
fin_passage
passage -n prod svc/vitrine 8081:80
curl -s http://localhost:8081 > prod.txt
fin_passage
""",
    "vitrine-helm-upgrade-et-rollback": """
V=vitrine/values-prod.yaml
sed -i 's/^message: .*/message: Bienvenue, version 2/' $V
helm upgrade vitrine-prod ./vitrine -n prod -f $V
kubectl -n prod rollout status deployment/vitrine --timeout=180s
bon=$(grep '^image:' $V)
sed -i 's/@sha256:.*/@sha256:0000000000000000000000000000000000000000000000000000000000000000/' $V
helm upgrade vitrine-prod ./vitrine -n prod -f $V
sleep 60
kubectl get pods -n prod > panne.txt
helm rollback vitrine-prod 2 -n prod
kubectl -n prod rollout status deployment/vitrine --timeout=180s
sed -i "s|^image:.*|$bon|" $V
helm upgrade vitrine-prod ./vitrine -n prod -f $V
kubectl -n prod rollout status deployment/vitrine --timeout=180s
sleep 10
""",
    "vitrine-depanner-pending": """
kubectl get pods
kubectl describe pod -l app=vitrine | grep FailedScheduling > diagnostic.txt
sed -i 's/memory: 256Gi/memory: 64Mi/' app.yaml
kubectl apply -f app.yaml
roule
""",
    "vitrine-depanner-configmap": """
kubectl logs deploy/vitrine > /dev/null 2>&1 || true
kubectl describe pod -l app=vitrine | grep 'not found' > diagnostic.txt
sed -i 's/vitrine-pge/vitrine-page/' app.yaml
kubectl apply -f app.yaml
roule
""",
    "vitrine-depanner-crashloop": """
sleep 15
kubectl logs deploy/vitrine 2>&1 | grep emerg | head -1 > diagnostic.txt
sed -i '/args:/d' app.yaml
kubectl apply -f app.yaml
roule
""",
    "vitrine-depanner-service": """
kubectl get endpointslices > diagnostic.txt
sed -i 's|app.kubernetes.io/name: vitrine|app: vitrine|' app.yaml
kubectl apply -f app.yaml
sleep 5
""",
    "vitrine-challenge-final": """
kubectl config use-context kind-vitrine
kubectl config set-context --current --namespace=prod
helm rollback vitrine-prod 1 -n prod
sed -i "s|^image:.*|$(grep '^image:' vitrine/values-recette.yaml)|" vitrine/values-prod.yaml
helm upgrade vitrine-prod ./vitrine -n prod -f vitrine/values-prod.yaml
sed -i 's/^message: .*/message: Recette, version 2/' vitrine/values-recette.yaml
helm upgrade vitrine-recette ./vitrine -n recette -f vitrine/values-recette.yaml
chmod 600 ~/.kube/vitrine.yaml
kubectl rollout status deployment/vitrine --timeout=180s
sleep 8
""",
    "k8s-creer-un-cluster-kind": f"""
printf 'kind: Cluster\\napiVersion: kind.x-k8s.io/v1alpha4\\nnodes:\\n  - role: control-plane\\n  - role: worker\\n  - role: worker\\n' > kind-atelier.yaml
kind create cluster --name atelier --config kind-atelier.yaml --image {NOEUD} --wait 180s
kubectl --context kind-atelier wait --for=condition=Ready nodes --all --timeout=180s
""",
    "k8s-premier-deploiement": f"""
kubectl create namespace demo-app
kubectl create deployment nginx --image=$LECON -n demo-app
kubectl scale deployment nginx --replicas=3 -n demo-app
kubectl expose deployment nginx --port=80 -n demo-app
kubectl rollout status deployment/nginx -n demo-app --timeout=180s
# Pas de « kubectl run -i » : quand wget finit avant que le terminal soit
# rattaché, une partie de la réponse se perd.
kubectl run client -n demo-app --restart=Never --image={BUSYBOX} -- sleep 300
kubectl wait -n demo-app --for=condition=Ready pod/client --timeout=180s
kubectl exec -n demo-app client -- wget -qO- http://nginx > reponse.html
kubectl delete pod client -n demo-app --now
""",
    "k8s-changer-de-contexte": """
kubectl config use-context recette
kubectl config set-context --current --namespace=kube-system
kubectl create configmap preuve --from-literal=origine=test
chmod 600 ~/.kube/config
""",
    "k8s-observer-la-reconciliation": """
rs=$(kubectl -n reconciliation get rs -l app=vitrine -o 'jsonpath={.items[0].metadata.name}')
avant=$(kubectl -n reconciliation get pods -l app=vitrine -o name)
kubectl -n reconciliation delete "$(echo "$avant" | head -1)"
kubectl -n reconciliation rollout status deployment/vitrine --timeout=180s
neuf=$(kubectl -n reconciliation get pods -l app=vitrine -o name | grep -v -x -F "$avant" | head -1)
kubectl -n reconciliation delete rs "$rs"
sleep 10
kubectl -n reconciliation rollout status deployment/vitrine --timeout=180s
uid=$(kubectl -n reconciliation get rs -l app=vitrine -o 'jsonpath={.items[0].metadata.uid}')
sed -i -e "s|^pod-recree:.*|pod-recree: ${neuf#pod/}|" -e "s|^uid-du-nouveau-replicaset:.*|uid-du-nouveau-replicaset: $uid|" releve.txt
""",
    "cka-deployment-rollout-rollback": """
kubectl -n lab rollout undo deployment/catalogue
kubectl -n lab rollout status deployment/catalogue --timeout=180s
kubectl -n lab set image deployment/catalogue nginx=nginx:1.30.6-alpine
kubectl -n lab rollout status deployment/catalogue --timeout=300s
kubectl -n lab annotate deployment/catalogue kubernetes.io/change-cause="livraison de nginx 1.30.6" --overwrite
""",
    "k8s-challenge-premier-deploiement": """
kubectl config use-context kind-boutique
kubectl config set-context --current --namespace=vitrine
kubectl create namespace vitrine
kubectl create deployment vitrine --image=$LECON --replicas=3
kubectl expose deployment vitrine --port=80
kubectl rollout status deployment/vitrine --timeout=180s
echo 'ImagePullBackOff : image nginx:1.300' > cause-stock.txt
sleep 2
sed -i "s|image: .*|image: $LECON|" stock.yaml
kubectl apply -f stock.yaml
kubectl -n catalogue rollout status deployment/stock --timeout=180s
chmod 600 ~/.kube/boutique.yaml
""",
}


def dsoxlab(*args: str) -> subprocess.CompletedProcess[str]:
    environnement = {**os.environ, "DSOXLAB_LANG": "fr", "COLUMNS": "100"}
    return subprocess.run(["dsoxlab", *args], cwd=RACINE, env=environnement, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, check=False)


def score(lab: str) -> tuple[int | None, str]:
    res = dsoxlab("check", lab)
    sortie = res.stdout + res.stderr
    trouve = re.search(r"(\d+) / 100 pts", sortie)
    echecs = "\n".join(li for li in sortie.splitlines() if "✘" in li)
    return (int(trouve.group(1)) if trouve else None), echecs or sortie[-1500:]


def jouer(lab: str, etapes: Path) -> str:
    """Rend une chaîne vide si le lab passe, sinon ce qui a échoué."""
    try:
        res = dsoxlab("start", lab)
        if res.returncode != 0:
            return "la préparation a échoué :\n" + (res.stdout + res.stderr)[-1500:]
        avant, detail = score(lab)
        if avant is None:
            return "check ne rend aucun score avant les gestes :\n" + detail
        if avant == 100:
            return "100/100 avant tout geste : les tests ne contrôlent rien"
        travail = RACINE / "labs" / lab / "challenge" / "work"
        travail.mkdir(parents=True, exist_ok=True)
        res = subprocess.run(["bash", "-c", PRELUDE + GESTES[lab]], cwd=travail, env={**os.environ, "ETAPES": str(etapes)},
                             stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            return f"un geste a échoué (code {res.returncode}) :\n" + (res.stdout + res.stderr)[-1500:]
        apres, detail = score(lab)
        if apres != 100:
            # Le code de bash est celui de la dernière commande : une erreur
            # survenue avant ne se voit que dans sa sortie d'erreur.
            return f"{apres}/100 après les gestes :\n{detail}\nErreurs des gestes :\n{res.stderr[-1500:]}"
        return ""
    finally:
        res = dsoxlab("clean", lab, "--yes")
        if res.returncode != 0:
            print(f"  attention, le nettoyage de {lab} a échoué : {(res.stdout + res.stderr)[-500:]}")


def main() -> int:
    meta = (RACINE / "meta.yml").read_text()
    catalogue = re.findall(r"^ {6}- ([a-z0-9-]+)\s*$", meta, re.M)
    manquants = [lab for lab in catalogue if lab not in GESTES]
    if "--liste" in sys.argv:
        print("\n".join(catalogue))
        return 0
    filtres = [a for a in sys.argv[1:] if not a.startswith("-")]
    choisis = [lab for lab in catalogue if not filtres or any(lab.startswith(f) for f in filtres)]
    if not choisis:
        print("aucun lab ne correspond")
        return 2
    absents = [outil for outil in ("dsoxlab", "docker", "kind", "kubectl", "helm", "curl") if not shutil.which(outil)]
    if absents:
        print("outils absents :", ", ".join(absents))
        return 2

    progression = RACINE / ".dsoxlab.db"
    sauvegarde = Path(tempfile.mkdtemp(prefix="tester-labs-"))
    if progression.exists():
        shutil.copy2(progression, sauvegarde / "db")
    etapes = sauvegarde / "etapes"
    etapes.mkdir()
    for nom, texte in ETATS.items():
        (etapes / f"{nom}.yaml").write_text(texte)

    echecs: list[str] = []
    try:
        for numero, lab in enumerate(choisis, 1):
            debut = time.monotonic()
            print(f"[{numero}/{len(choisis)}] {lab} ... ", end="", flush=True)
            probleme = "aucun geste écrit dans ce script" if lab in manquants else jouer(lab, etapes)
            print(f"{'ÉCHEC' if probleme else 'ok'} ({time.monotonic() - debut:.0f} s)")
            if probleme:
                echecs.append(lab)
                print("  " + probleme.replace("\n", "\n  "))
    finally:
        if (sauvegarde / "db").exists():
            shutil.copy2(sauvegarde / "db", progression)
        else:
            progression.unlink(missing_ok=True)
        shutil.rmtree(sauvegarde)

    print(f"\n{len(choisis) - len(echecs)}/{len(choisis)} labs passent.")
    if echecs:
        print("En échec :", ", ".join(echecs))
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
