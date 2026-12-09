# La vitrine ne démarre pas : une ConfigMap introuvable

Quand un Pod pointe vers une ConfigMap ou un Secret qui n'existe pas, son conteneur ne démarre jamais. Il n'y a aucun log à lire : la réponse est dans les événements.

Page liée : [Déboguer une application](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Avant de commencer

```bash
dsoxlab start vitrine-depanner-configmap
```

Le lab ouvre un terminal dans son répertoire de travail, sur le cluster `vitrine`. Sorties relevées le 9 décembre 2026 avec kind 0.33.0, kubectl 1.36.0 et Kubernetes 1.37.0, sur Ubuntu 24.04.5. Vos noms et vos durées seront différents.

## 1. Un Pod qui ne démarre jamais

Vous travaillez dans un namespace à part, `essai`. Créez un Pod dont le mot de passe vient d'un Secret qui n'existe pas :

```bash
kubectl create namespace essai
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
kubectl -n essai apply -f lecteur.yaml
kubectl -n essai get pod lecteur
```

```text
NAME      READY   STATUS                       RESTARTS   AGE
lecteur   0/1     CreateContainerConfigError   0          8s
```

Essayez les logs. Ils refusent, parce que le conteneur n'a jamais démarré :

```bash
kubectl -n essai logs lecteur
```

```text
Error from server (BadRequest): container "web" in pod "lecteur" is waiting to start: CreateContainerConfigError
```

La raison est dans les événements. `kubectl events` les liste pour un objet :

```bash
kubectl -n essai events --for pod/lecteur
```

```text
LAST SEEN           TYPE      REASON      OBJECT        MESSAGE
8s                  Normal    Scheduled   Pod/lecteur   Successfully assigned essai/lecteur to vitrine-worker
6s (x2 over 7s)     Normal    Pulled      Pod/lecteur   Container image "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb" already present on machine and can be accessed by the pod
6s (x2 over 7s)     Warning   Failed      Pod/lecteur   Error: secret "acces-absent" not found
```

`kubectl -n essai describe pod lecteur` montre les mêmes événements dans sa section `Events:`.

La ligne `Failed` nomme l'objet manquant. Nettoyez :

```bash
kubectl delete namespace essai
rm lecteur.yaml
```

## 2. Réparer la vitrine

Une vitrine du namespace `depanner-configmap` ne démarre pas. `dsoxlab start` y a déjà placé votre terminal. Si vous avez changé de contexte depuis, lancez `kubectl config set-context --current --namespace=depanner-configmap`.

1. Regardez son Pod, puis essayez `kubectl logs` dessus.
2. Trouvez l'erreur dans les événements et écrivez-la sur une ligne dans `diagnostic.txt`.
3. Réparez `app.yaml`, puis appliquez-le de nouveau.

Une réparation faite seulement avec `kubectl edit` n'est pas acceptée : le fichier doit être juste.

## Vérifier

```bash
dsoxlab check vitrine-depanner-configmap
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : vous l'utilisez toute la journée.
