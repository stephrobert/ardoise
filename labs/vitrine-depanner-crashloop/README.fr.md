# La vitrine redémarre en boucle : lire les logs précédents

`CrashLoopBackOff` veut dire qu'un conteneur démarre, s'arrête, et que Kubernetes attend plus longtemps avant chaque nouvel essai. Le conteneur écrit en général pourquoi il s'arrête, et son log le garde.

Page liée : [Déboguer une application](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Avant de commencer

```bash
dsoxlab start vitrine-depanner-crashloop
```

Le lab ouvre un terminal dans son répertoire de travail, sur le cluster `vitrine`. Sorties relevées le 9 décembre 2026 avec kind 0.33.0, kubectl 1.36.0 et Kubernetes 1.37.0, sur Ubuntu 24.04.5. Vos noms et vos durées seront différents.

## 1. Un conteneur qui sort aussitôt

Vous travaillez dans un namespace à part, `essai`. Lancez un Pod dont la commande écrit une ligne puis s'arrête avec un code d'erreur :

```bash
kubectl create namespace essai
kubectl -n essai run court --image=busybox:1.37@sha256:bdf57e528e45e4433820e045b29b4597825a1c9e38353532d90a01445013f82e -- sh -c 'echo je-pars; exit 3'
```

Attendez environ 25 secondes. Avant de regarder, notez ce que vous attendez dans les colonnes `STATUS` et `RESTARTS`. Puis vérifiez :

```bash
kubectl -n essai get pods
```

```text
NAME    READY   STATUS   RESTARTS      AGE
court   0/1     Error    2 (24s ago)   25s
```

Le statut affiche `Error` entre deux essais, puis `CrashLoopBackOff` quand l'attente s'allonge. N'attendez pas le second : les événements racontent déjà l'histoire. Complétez la commande avec l'objet à lire :

```bash
kubectl -n essai events --for ____/court
```

```text
LAST SEEN           TYPE      REASON      OBJECT      MESSAGE
25s                 Normal    Scheduled   Pod/court   Successfully assigned essai/court to vitrine-worker
11s (x3 over 25s)   Normal    Pulled      Pod/court   Container image "busybox:1.37@sha256:bdf57e528e45e4433820e045b29b4597825a1c9e38353532d90a01445013f82e" already present on machine and can be accessed by the pod
11s (x3 over 25s)   Normal    Created     Pod/court   Container created
11s (x3 over 25s)   Normal    Started     Pod/court   Container started
10s (x2 over 23s)   Warning   BackOff     Pod/court   Back-off restarting failed container court in pod court_essai(c800ac6c-7119-40a7-ba82-f667c017ddfd)
```

Le conteneur a été créé et démarré trois fois, et la dernière ligne dit que Kubernetes ralentit. Les événements ne disent pas pourquoi il s'arrête : c'est le log du conteneur qui le dit.

```bash
kubectl -n essai logs court
```

```text
je-pars
```

Le code de sortie est dans le statut du Pod. Complétez le chemin : le dernier lancement est dans `lastState`, sous la clé qui décrit un conteneur arrêté.

```bash
kubectl -n essai get pod court -o jsonpath='{.status.containerStatuses[0].lastState.____.exitCode}'
```

```text
3
```

Nettoyez :

```bash
kubectl delete namespace essai
```

## 2. Réparer la vitrine

Une vitrine du namespace `depanner-crashloop` redémarre en boucle. `dsoxlab start` y a déjà placé votre terminal. Si vous avez changé de contexte depuis, lancez `kubectl config set-context --current --namespace=depanner-crashloop`. `args` remplace la commande par défaut (`CMD`) de l'image. Le test accepte des `args` sans l'option fautive, ou aucun `args`.

1. Lisez dans cet ordre : `kubectl get pods` (`RESTARTS` monte, et le statut affiche `Error`, puis `CrashLoopBackOff` : n'attendez pas le second), `kubectl events --for pod/<nom>`, puis `kubectl logs`. Ne vérifiez le contexte que si la vitrine n'apparaît pas dans la liste.
2. Écrivez la ligne d'erreur dans `diagnostic.txt`.
3. Réparez `app.yaml`, puis appliquez-le de nouveau.

Une réparation faite seulement avec `kubectl edit` n'est pas acceptée : le fichier doit être juste.

## Vérifier

```bash
dsoxlab check vitrine-depanner-crashloop
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : vous l'utilisez toute la journée.
