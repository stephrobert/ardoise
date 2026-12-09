# La vitrine ne démarre pas : lire un Pod bloqué en Pending

Un Pod en `Pending` est accepté par Kubernetes, mais aucun nœud ne peut encore le faire tourner. La raison est écrite dans les événements du Pod.

Pages liées : [Pods Pending](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/operer/pods-pending-kubernetes/) et [Déboguer une application](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Avant de commencer

```bash
dsoxlab start vitrine-depanner-pending
```

Le lab ouvre un terminal dans son répertoire de travail, sur le cluster `vitrine`. Sorties relevées le 9 décembre 2026 avec kind 0.33.0, kubectl 1.36.0 et Kubernetes 1.37.0, sur Ubuntu 24.04.5. Vos noms et vos durées seront différents.

## 1. Lire un Pod Pending

Vous travaillez dans un namespace à part, `essai`. Le Pod ci-dessous doit demander 64 unités de la ressource qui compte les processeurs, bien plus qu'un nœud n'en a. Remplacez `____` par le nom de cette ressource, puis lancez :

```bash
cat > gourmand.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: gourmand
spec:
  containers:
    - name: web
      image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
      resources:
        requests:
          ____: "64"
EOF
kubectl create namespace essai
kubectl -n essai apply -f gourmand.yaml
```

Avant la commande suivante, notez ce que vous attendez dans la colonne `STATUS`. Puis vérifiez :

```bash
kubectl -n essai get pod gourmand
```

```text
NAME       READY   STATUS    RESTARTS   AGE
gourmand   0/1     Pending   0          5s
```

Le Pod est accepté, mais rien ne l'exécute. La raison est dans ses événements. Complétez la commande avec le verbe qui liste les événements :

```bash
kubectl -n essai ____ --for pod/gourmand
```

```text
LAST SEEN   TYPE      REASON             OBJECT         MESSAGE
5s          Warning   FailedScheduling   Pod/gourmand   0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient cpu. preemption: 0/3 nodes are available: 3 Preemption is not helpful for scheduling.
```

Si votre ligne ne nomme pas `cpu`, votre manifeste ne correspond pas : relisez-le. `kubectl describe pod gourmand` montre les mêmes événements dans sa section `Events:`.

Lisez la ligne de gauche à droite : aucun des 3 nœuds ne peut prendre le Pod. Le plan de contrôle refuse les Pods ordinaires (le taint). Les deux workers n'ont pas la ressource nommée dans la ligne, ici `cpu`.

Nettoyez :

```bash
kubectl delete namespace essai
rm gourmand.yaml
```

## 2. Réparer la vitrine

Une vitrine du namespace `depanner-pending` ne démarre pas. `dsoxlab start` y a déjà placé votre terminal. Si vous avez changé de contexte depuis, lancez `kubectl config set-context --current --namespace=depanner-pending`. `resources.requests.memory` est la quantité de mémoire que le Pod demande au cluster de réserver. Le test accepte une demande de 1 Gio au plus, ou aucune demande.

1. Lisez dans cet ordre : `kubectl get pods`, puis `kubectl events --for pod/<nom>`. Ne vérifiez le contexte que si la vitrine n'apparaît pas dans la liste.
2. Écrivez cette raison sur une ligne dans `diagnostic.txt`.
3. Réparez `app.yaml`, puis appliquez-le de nouveau.

Une réparation faite seulement avec `kubectl edit` n'est pas acceptée : le fichier doit être juste.

## Vérifier

```bash
dsoxlab check vitrine-depanner-pending
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : vous l'utilisez toute la journée.
