# Dire à Kubernetes quand la vitrine sait répondre

Deux sondes, deux effets différents. Vous allez casser chacune pour les reconnaître.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-probes
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

Un Pod `Running` n'est pas forcément capable de répondre. Une sonde (*probe*) est un test que le cluster fait lui-même.

## 1. Poser une readiness

Ouvrez le fichier avec `nano app.yaml`, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X`. En YAML, les espaces en début de ligne comptent.

Sous `ports:`, au même niveau que lui :

```yaml
          readinessProbe:
            httpGet:
              path: /
              port: 80
```

```bash
kubectl apply -f app.yaml
kubectl rollout status deployment/vitrine
```

## 2. La casser

Changez son `port` en `8080`, appliquez, attendez 40 secondes :

```bash
kubectl apply -f app.yaml
kubectl get pods
kubectl get endpointslices
```

```text
NAME                       READY   STATUS    RESTARTS   AGE
vitrine-56759bc799-f9p6s   1/1     Running   0          49s
vitrine-56759bc799-kpdpb   1/1     Running   0          51s
vitrine-56759bc799-m9wcq   1/1     Running   0          50s
vitrine-6f9c6fddf5-9znk4   0/1     Running   0          40s
```

```bash
kubectl describe endpointslices
```

```text
...
  - Addresses:  10.244.1.16
    Conditions:
      Ready:    true
    TargetRef:  Pod/vitrine-56759bc799-rq8jd
...
  - Addresses:  10.244.1.17
    Conditions:
      Ready:    false
    TargetRef:  Pod/vitrine-6f9c6fddf5-z64dt
...
```

Le Pod qui n'est pas prêt figure dans la liste, avec `Ready: false` : le Service ne lui envoie rien. La colonne `ENDPOINTS` seule ne le dit pas.

Le nouveau Pod tourne mais n'est pas prêt. La mise à jour s'arrête là, et les trois anciens servent toujours. La cause est en bas de `kubectl describe pod <nom>` :

```text
Warning  Unhealthy  ...  Readiness probe failed: Get "http://10.244.2.11:8080/": dial tcp 10.244.2.11:8080: connect: connection refused
```

```bash
kubectl get pods > readiness.txt
```

## 3. Réparer

Remettez `80` et appliquez.

## 4. Une liveness fausse

Ajoutez une liveness, d'abord juste (port 80), et appliquez. Puis changez son port en `8080`.

```yaml
          livenessProbe:
            httpGet:
              path: /
              port: 80
```

```bash
kubectl apply -f app.yaml
kubectl get pods
```

Après 45 secondes :

```text
vitrine-778f665b4b-5fjq6   1/1     Running   1 (14s ago)   45s
...
```

`RESTARTS` monte : Kubernetes redémarre le conteneur. Après environ deux minutes et demie, l'état `CrashLoopBackOff` apparaît :

```text
vitrine-778f665b4b-fw58m   0/1   CrashLoopBackOff   4 (2s ago)    2m33s
```

```bash
kubectl get pods > liveness.txt
```

Notez que les trois anciens Pods ont été remplacés : une liveness fausse peut mettre toute l'application en panne. Remettez `80` et appliquez.

## Vérifier

```bash
dsoxlab check vitrine-probes
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
