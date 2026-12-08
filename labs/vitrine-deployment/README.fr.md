# Décrire trois Pods et laisser Kubernetes les tenir

Au lieu d'ordonner un Pod, vous décrivez ce que vous voulez. Le cluster s'en charge et le maintient.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-deployment
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

Le fichier `app.yaml` est déjà dans votre dossier. Lisez-le :

```bash
cat app.yaml
```

Il demande trois copies (`replicas: 3`) d'un Pod qui porte le label `app: vitrine`.

## 1. Regarder avant d'envoyer

```bash
kubectl diff -f app.yaml
```

```text
--- /tmp/LIVE-492533730/apps.v1.Deployment.vitrine.vitrine
+++ /tmp/MERGED-349382074/apps.v1.Deployment.vitrine.vitrine
@@ -0,0 +1,41 @@
+apiVersion: apps/v1
+kind: Deployment
...
+  replicas: 3
...
```

Les lignes `+` seraient ajoutées. Rien n'est encore envoyé.

## 2. Appliquer

```bash
kubectl apply -f app.yaml
```

```text
deployment.apps/vitrine created
```

## 3. Lire les objets créés

```bash
kubectl get deploy,rs,pods
```

```text
NAME                      READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/vitrine   3/3     3            3           8s

NAME                                DESIRED   CURRENT   READY   AGE
replicaset.apps/vitrine-5769966d8   3         3         3       8s

NAME                          READY   STATUS    RESTARTS   AGE
pod/vitrine-5769966d8-j8fs4   1/1     Running   0          8s
pod/vitrine-5769966d8-n86dz   1/1     Running   0          8s
pod/vitrine-5769966d8-x4h4r   1/1     Running   0          8s
```

Le Deployment a créé un ReplicaSet, qui compte les Pods. Le nom d'un Pod contient le nom du ReplicaSet.

## 4. Supprimer un Pod

Dans un second terminal, suivez les Pods (`-w` affiche chaque changement, `Ctrl+C` arrête) :

```bash
kubectl get pods -w
```

Dans le premier, supprimez un Pod avec **son** nom :

```bash
kubectl delete pod vitrine-5769966d8-j8fs4
```

```text
vitrine-5769966d8-j8fs4   1/1     Terminating         0          11s
vitrine-5769966d8-9rt4j   0/1     Pending             0          0s
vitrine-5769966d8-9rt4j   0/1     ContainerCreating   0          0s
vitrine-5769966d8-9rt4j   1/1     Running             0          1s
```

```bash
kubectl describe rs vitrine
```

```text
Events:
  Type    Reason            Age   From                   Message
  Normal  SuccessfulCreate  20s   replicaset-controller  Created pod: vitrine-5769966d8-x4h4r
  Normal  SuccessfulCreate  20s   replicaset-controller  Created pod: vitrine-5769966d8-n86dz
  Normal  SuccessfulCreate  20s   replicaset-controller  Created pod: vitrine-5769966d8-j8fs4
  Normal  SuccessfulCreate  9s    replicaset-controller  Created pod: vitrine-5769966d8-9rt4j
```

La dernière ligne est le remplaçant : un Pod neuf, avec un autre nom.

## 5. Changer le chiffre à la main

```bash
kubectl scale deployment vitrine --replicas=5
kubectl get pods
```

```text
NAME                      READY   STATUS    RESTARTS   AGE
vitrine-5769966d8-477gs   1/1     Running   0          8s
vitrine-5769966d8-69mth   1/1     Running   0          21s
vitrine-5769966d8-gc9wk   1/1     Running   0          21s
vitrine-5769966d8-k6vwb   1/1     Running   0          8s
vitrine-5769966d8-m7nr7   1/1     Running   0          21s
```

Cinq Pods. Réappliquez le fichier, qui dit toujours 3 :

```bash
kubectl apply -f app.yaml
kubectl get pods
```

```text
deployment.apps/vitrine configured
NAME                      READY   STATUS    RESTARTS   AGE
vitrine-5769966d8-9rt4j   1/1     Running   0          21s
vitrine-5769966d8-n86dz   1/1     Running   0          32s
vitrine-5769966d8-x4h4r   1/1     Running   0          32s
```

Le fichier a gagné. On change le fichier, pas le cluster à la main.

## Vérifier

```bash
dsoxlab check vitrine-deployment
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
