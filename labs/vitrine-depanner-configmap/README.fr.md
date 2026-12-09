# La vitrine ne démarre pas : une ConfigMap introuvable

Quand un Pod pointe vers une ConfigMap ou un Secret qui n'existe pas, son conteneur ne démarre jamais. Il n'y a aucun log à lire : la réponse est dans les événements.

Page liée : [Déboguer une application](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Avant de commencer

```bash
dsoxlab start vitrine-depanner-configmap
```

Le lab ouvre un terminal dans son répertoire de travail, sur le cluster `vitrine`. Sorties relevées le 9 décembre 2026 avec kind 0.33.0, kubectl 1.36.0 et Kubernetes 1.37.0, sur Ubuntu 24.04.5. Vos noms et vos durées seront différents.

## 1. Un Pod qui ne démarre jamais

Vous travaillez dans un namespace à part, `essai`. Le Pod ci-dessous lit un mot de passe dans un Secret qui n'existe pas :

```bash
cat > lecteur.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: lecteur
spec:
  containers:
    - name: web
      image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
      env:
        - name: MOT_DE_PASSE
          valueFrom:
            secretKeyRef:
              name: acces-absent
              key: motdepasse
EOF
kubectl create namespace essai
kubectl -n essai apply -f lecteur.yaml
```

Attendez 10 secondes. Avant de regarder, notez ce que vous attendez dans la colonne `STATUS` : le Pod tourne-t-il, ou non ?

```bash
kubectl -n essai get pods
```

```text
NAME      READY   STATUS                       RESTARTS   AGE
lecteur   0/1     CreateContainerConfigError   0          10s
```

Le conteneur n'a jamais démarré. Lisez les événements. Complétez le nom du Pod :

```bash
kubectl -n essai events --for pod/____
```

```text
LAST SEEN          TYPE      REASON      OBJECT        MESSAGE
10s                Normal    Scheduled   Pod/lecteur   Successfully assigned essai/lecteur to vitrine-worker
9s (x2 over 10s)   Normal    Pulled      Pod/lecteur   Container image "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb" already present on machine and can be accessed by the pod
9s (x2 over 10s)   Warning   Failed      Pod/lecteur   Error: secret "acces-absent" not found
```

La ligne `Failed` nomme l'objet manquant. Un conteneur qui n'a jamais démarré n'a pas de log : `kubectl logs` ne peut que refuser.

```bash
kubectl -n essai logs lecteur
```

```text
Error from server (BadRequest): container "web" in pod "lecteur" is waiting to start: CreateContainerConfigError
```

Créez le Secret manquant. Complétez le type d'objet, attendez 15 secondes, puis regardez de nouveau le Pod :

```bash
kubectl -n essai create ____ generic acces-absent --from-literal=motdepasse=ouvre-toi
kubectl -n essai get pods
```

```text
NAME      READY   STATUS    RESTARTS   AGE
lecteur   1/1     Running   0          25s
```

Kubernetes réessaie tout seul dès que l'objet existe : vous n'avez pas touché au Pod. Nettoyez :

```bash
kubectl delete namespace essai
rm lecteur.yaml
```

## 2. Réparer la vitrine

Une vitrine du namespace `depanner-configmap` ne démarre pas. `dsoxlab start` y a déjà placé votre terminal. Si vous avez changé de contexte depuis, lancez `kubectl config set-context --current --namespace=depanner-configmap`.

1. Lisez dans cet ordre : `kubectl get pods`, `kubectl events --for pod/<nom>`, puis `kubectl logs`, qui refuse ici. Ne vérifiez le contexte que si la vitrine n'apparaît pas dans la liste.
2. Écrivez l'erreur sur une ligne dans `diagnostic.txt`.
3. Réparez `app.yaml`, puis appliquez-le de nouveau.

Une réparation faite seulement avec `kubectl edit` n'est pas acceptée : le fichier doit être juste.

## Vérifier

```bash
dsoxlab check vitrine-depanner-configmap
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : vous l'utilisez toute la journée.
