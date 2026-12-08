# Un Pod seul ne revient pas

Vous lancez la vitrine dans un Pod, sans rien autour, puis vous la supprimez.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-pod-seul
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

## 1. Lancer la vitrine seule

Un Pod est ce que Kubernetes lance : le plus souvent un seul conteneur. L'image est désignée par son tag et son digest.

```bash
kubectl run vitrine \
  --image=nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea
```

```text
pod/vitrine created
```

```bash
kubectl get pods -o wide
```

```text
NAME      READY   STATUS    RESTARTS   AGE   IP           NODE             ...
vitrine   1/1     Running   0          7s    10.244.1.2   vitrine-worker   ...
```

`-o wide` ajoute des colonnes : `IP`, l'adresse de ce Pod, et `NODE`, le nœud choisi. Tant que `STATUS` n'est pas `Running`, relancez la commande. Puis gardez la sortie :

```bash
kubectl get pods -o wide > pod.txt
```

## 2. Le supprimer

Avant de lancer la commande, prédisez : va-t-il revenir ?

```bash
kubectl delete pod vitrine
kubectl get pods
```

```text
pod "vitrine" deleted from vitrine namespace
No resources found in vitrine namespace.
```

Il ne revient pas. Personne n'était chargé de le recréer.

## Vérifier

```bash
dsoxlab check vitrine-pod-seul
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
