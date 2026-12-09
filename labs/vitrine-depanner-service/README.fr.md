# La vitrine tourne mais personne ne l'atteint : un Service vide

Un Service envoie le trafic vers les Pods dont les labels correspondent à son `selector`. Si aucun ne correspond, les Pods peuvent être en parfaite santé et le Service n'a toujours aucune adresse où envoyer.

Page liée : [Déboguer une application](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Avant de commencer

```bash
dsoxlab start vitrine-depanner-service
```

Le lab ouvre un terminal dans son répertoire de travail, sur le cluster `vitrine`. Sorties relevées le 9 décembre 2026 avec kind 0.33.0, kubectl 1.36.0 et Kubernetes 1.37.0, sur Ubuntu 24.04.5. Vos noms et vos durées seront différents.

## 1. Un Service sans endpoint

Vous travaillez dans un namespace à part, `essai`. Un Pod `plat` porte le label `menu: soir`, et un Service `carte` cherche `menu: midi` :

```bash
cat > carte.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: plat
  labels:
    menu: soir
spec:
  containers:
    - name: web
      image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
---
apiVersion: v1
kind: Service
metadata:
  name: carte
spec:
  selector:
    menu: midi
  ports:
    - port: 80
      targetPort: 80
EOF
kubectl create namespace essai
kubectl -n essai apply -f carte.yaml
kubectl -n essai wait --for=condition=Ready pod/plat --timeout=90s
```

Avant les commandes suivantes, notez combien d'adresses vous attendez dans la colonne `ENDPOINTS`. Regardez d'abord le Pod. Complétez l'option qui affiche les labels à côté des Pods :

```bash
kubectl -n essai get pods --____
```

```text
NAME   READY   STATUS    RESTARTS   AGE   LABELS
plat   1/1     Running   0          1s    menu=soir,topology.kubernetes.io/zone=zone-b
```

Le Pod est sain : ses événements et son log n'ont rien à dire. Regardez ce que le Service a trouvé :

```bash
kubectl -n essai get endpointslices
```

```text
NAME          ADDRESSTYPE   PORTS     ENDPOINTS   AGE
carte-br65b   IPv4          <unset>   <unset>     1s
```

Aucune erreur, et aucune adresse. Comparez les labels du Pod avec le sélecteur du Service, que vous lisez avec `kubectl -n essai get service carte -o jsonpath='{.spec.selector}'`.

Corrigez le label du Pod pour qu'il corresponde. Complétez la valeur :

```bash
kubectl -n essai label pod plat menu=____ --overwrite
kubectl -n essai get endpointslices
```

```text
NAME          ADDRESSTYPE   PORTS   ENDPOINTS     AGE
carte-br65b   IPv4          80      10.244.1.13   4s
```

Votre adresse et le suffixe du nom seront différents. Si `ENDPOINTS` affiche encore `<unset>`, le label ne correspond pas encore au sélecteur.

Nettoyez :

```bash
kubectl delete namespace essai
rm carte.yaml
```

## 2. Réparer la vitrine

Une vitrine du namespace `depanner-service` a des Pods `Running`, et pourtant elle n'est pas joignable. `dsoxlab start` y a déjà placé votre terminal. Si vous avez changé de contexte depuis, lancez `kubectl config set-context --current --namespace=depanner-service`.

1. Lisez dans cet ordre : `kubectl get pods --show-labels`, puis `kubectl get endpointslices`. Les Pods tournent : leurs événements et leurs logs n'ont rien à dire ici. Ne vérifiez le contexte que si la vitrine n'apparaît pas dans la liste.
2. Écrivez sur une ligne dans `diagnostic.txt` ce que vous voyez.
3. Réparez `app.yaml`, puis appliquez-le de nouveau.

Une réparation faite seulement avec `kubectl edit` n'est pas acceptée : le fichier doit être juste.

## Vérifier

```bash
dsoxlab check vitrine-depanner-service
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : vous l'utilisez toute la journée.
