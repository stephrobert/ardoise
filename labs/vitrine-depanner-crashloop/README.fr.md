# La vitrine redémarre en boucle : lire les logs précédents

`CrashLoopBackOff` veut dire qu'un conteneur démarre, s'arrête, et que Kubernetes attend plus longtemps avant chaque nouvel essai. Le conteneur écrit en général pourquoi il s'arrête, et le log du lancement précédent le garde.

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
kubectl -n essai get pod court --watch
```

```text
NAME    READY   STATUS              RESTARTS   AGE
court   0/1     ContainerCreating   0          2s
court   0/1     Running             0          5s
court   0/1     CrashLoopBackOff    1 (3s ago) 7s
```

Arrêtez la surveillance avec `Ctrl+C`. Il a suffi d'environ 7 secondes ici ; avec une application qui met du temps à échouer, comptez plus. La ligne écrite par le conteneur est dans le log du lancement précédent :

```bash
kubectl -n essai logs court --previous
```

```text
je-pars
```

Nettoyez :

```bash
kubectl delete namespace essai
```

## 2. Réparer la vitrine

Une vitrine du namespace `depanner-crashloop` redémarre en boucle. `dsoxlab start` y a déjà placé votre terminal. Si vous avez changé de contexte depuis, lancez `kubectl config set-context --current --namespace=depanner-crashloop`. `args` remplace la commande par défaut (`CMD`) de l'image. Le test accepte des `args` sans l'option fautive, ou aucun `args`.

1. Regardez son Pod : `RESTARTS` monte, et le statut affiche `Error`, puis `CrashLoopBackOff`. N'attendez pas le second.
2. Lisez la cause avec `kubectl logs` (ou `kubectl logs --previous` pour le lancement d'avant) et écrivez la ligne d'erreur dans `diagnostic.txt`.
3. Réparez `app.yaml`, puis appliquez-le de nouveau.

Une réparation faite seulement avec `kubectl edit` n'est pas acceptée : le fichier doit être juste.

## Vérifier

```bash
dsoxlab check vitrine-depanner-crashloop
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : vous l'utilisez toute la journée.
