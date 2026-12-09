# La vitrine tourne mais personne ne l'atteint : un Service vide

Un Service envoie le trafic vers les Pods dont les labels correspondent à son `selector`. Si aucun ne correspond, les Pods peuvent être en parfaite santé et le Service n'a toujours aucune adresse où envoyer.

Page liée : [Déboguer une application](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Avant de commencer

```bash
dsoxlab start vitrine-depanner-service
```

Le lab ouvre un terminal dans son répertoire de travail, sur le cluster `vitrine`. Sorties relevées le 9 décembre 2026 avec kind 0.33.0, kubectl 1.36.0 et Kubernetes 1.37.0, sur Ubuntu 24.04.5. Vos noms et vos durées seront différents.

## 1. Un Service sans endpoint

Vous travaillez dans un namespace à part, `essai`. Lancez un Pod étiqueté `menu=soir`, et un Service qui cherche `menu=midi` :

```bash
kubectl create namespace essai
kubectl -n essai run plat --image=nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb --labels=menu=soir
kubectl -n essai wait --for=condition=Ready pod/plat --timeout=90s
kubectl -n essai create service clusterip carte --tcp=80:80 --dry-run=client -o yaml | sed 's/app: carte/menu: midi/' | kubectl -n essai apply -f -
kubectl -n essai get endpointslices
```

```text
NAME          ADDRESSTYPE   PORTS     ENDPOINTS   AGE
carte-p5lvz   IPv4          <unset>   <unset>     3s
```

Aucune erreur, et aucune adresse. Mettez les labels à côté du selector :

```bash
kubectl -n essai get pods --show-labels
```

```text
NAME   READY   STATUS    RESTARTS   AGE   LABELS
plat   1/1     Running   0          3s    menu=soir,topology.kubernetes.io/zone=zone-a
```

Le Pod dit `soir`, le Service cherche `midi`. Ici, le plus simple est de changer le label du Pod :

```bash
kubectl -n essai label pod plat menu=midi --overwrite
kubectl -n essai get endpointslices
```

```text
NAME          ADDRESSTYPE   PORTS   ENDPOINTS    AGE
carte-p5lvz   IPv4          80      10.244.2.5   6s
```

Nettoyez :

```bash
kubectl delete namespace essai
```

## 2. Réparer la vitrine

Une vitrine du namespace `depanner-service` a des Pods `Running`, et pourtant elle n'est pas joignable. `dsoxlab start` y a déjà placé votre terminal. Si vous avez changé de contexte depuis, lancez `kubectl config set-context --current --namespace=depanner-service`.

1. Regardez ses endpoints et les labels de ses Pods.
2. Écrivez sur une ligne dans `diagnostic.txt` ce que vous voyez.
3. Réparez `app.yaml`, puis appliquez-le de nouveau.

Une réparation faite seulement avec `kubectl edit` n'est pas acceptée : le fichier doit être juste.

## Vérifier

```bash
dsoxlab check vitrine-depanner-service
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : vous l'utilisez toute la journée.
