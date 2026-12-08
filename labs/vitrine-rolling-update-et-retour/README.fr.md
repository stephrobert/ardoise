# Livrer une version, la casser, revenir

Vous mettez la vitrine à jour sans la couper, puis vous provoquez une panne sans conséquence pour la comprendre.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-rolling-update-et-retour
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

## 1. Passer en 1.30.5

Ouvrez le fichier avec `nano app.yaml`, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X`. En YAML, les espaces en début de ligne comptent.

Remplacez la ligne `image:` par :

```yaml
          image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```bash
kubectl diff -f app.yaml
kubectl apply -f app.yaml
kubectl rollout status deployment/vitrine
```

```text
deployment.apps/vitrine configured
service/vitrine unchanged
configmap/vitrine-page unchanged
...
Waiting for deployment "vitrine" rollout to finish: 2 out of 3 new replicas have been updated...
...
deployment "vitrine" successfully rolled out
```

Les Pods sont remplacés un par un.

## 2. Lire la version servie

Dans un **second terminal**, ouvrez le passage et laissez-le tourner :

```bash
kubectl port-forward svc/vitrine 8080:80
```

```text
Forwarding from 127.0.0.1:8080 -> 80
Forwarding from [::1]:8080 -> 80
```

```bash
curl -sI http://localhost:8080
curl -sI http://localhost:8080 > reponse.txt
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
...
```

## 3. Une image qui n'existe pas

Mettez ce digest, composé de zéros, puis appliquez et attendez une minute :

```yaml
          image: nginx:1.30.5@sha256:0000000000000000000000000000000000000000000000000000000000000000
```

```bash
kubectl apply -f app.yaml
kubectl get pods
```

```text
NAME                       READY   STATUS         RESTARTS   AGE
vitrine-6957d98d8b-l9ghb   1/1     Running        0          93s
vitrine-6957d98d8b-qqt6q   1/1     Running        0          101s
vitrine-6957d98d8b-xxv4w   1/1     Running        0          85s
vitrine-78b4877d7d-7h4mp   0/1     ErrImagePull   0          60s
```

`ErrImagePull` et `ImagePullBackOff` désignent la même panne : l'image ne se télécharge pas. L'affichage alterne.

```bash
kubectl get pods > panne.txt
```

## 4. Lire la cause

```bash
kubectl describe pod <nom-du-pod-en-échec>
```

```text
Events:
  Normal   Pulling    ...  Pulling image "nginx:1.30.5@sha256:0000..."
  Warning  Failed     ...  Failed to pull image ...: not found
  Normal   BackOff    ...  Back-off pulling image "nginx:1.30.5@sha256:0000..."
  Warning  Failed     ...  Error: ImagePullBackOff
```

La vitrine répond toujours : relancez le `curl`.

## 5. Revenir par le fichier

Remettez la bonne ligne `image:` de l'étape 1.

```bash
kubectl apply -f app.yaml
kubectl rollout status deployment/vitrine
```

```text
deployment "vitrine" successfully rolled out
```

## Vérifier

```bash
dsoxlab check vitrine-rolling-update-et-retour
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
