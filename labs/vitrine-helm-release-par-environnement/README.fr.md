# Un chart, deux releases

Le même chart, installé deux fois avec des réglages différents.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-helm-release-par-environnement
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

Helm 4.3.3 est nécessaire : `helm version` doit afficher `v4.`.

## 1. Installer la recette

Une **release** est une installation du chart. `-n` choisit le namespace, `--create-namespace` le crée, `-f` donne les réglages.

```bash
helm install vitrine-recette ./vitrine -n recette --create-namespace -f vitrine/values-recette.yaml
```

```text
NAME: vitrine-recette
NAMESPACE: recette
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
...
```

## 2. Installer la production

```bash
helm install vitrine-prod ./vitrine -n prod --create-namespace -f vitrine/values-prod.yaml
```

```text
NAME: vitrine-prod
LAST DEPLOYED: Tue Dec  8 21:16:55 2026
NAMESPACE: prod
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
```

## 3. Retrouver ce qui est installé

```bash
helm list -A
helm get values vitrine-prod -n prod
```

```text
NAME             NAMESPACE   REVISION   ...   STATUS     CHART
vitrine-prod     prod        1          ...   deployed   vitrine-0.1.0
vitrine-recette  recette     1          ...   deployed   vitrine-0.1.0

USER-SUPPLIED VALUES:
image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
message: Bienvenue
replicas: 3
```

```bash
kubectl get pods -n recette
kubectl get pods -n prod
```

Un Pod en recette, trois en production.

## 4. Comparer les deux pages

Ouvrez deux autres terminaux, un passage dans chacun, sur deux ports différents :

```bash
kubectl port-forward -n recette svc/vitrine 8080:80
```

```bash
kubectl port-forward -n prod svc/vitrine 8081:80
```

Dans le terminal du lab :

```bash
curl -s http://localhost:8080
curl -s http://localhost:8081
```

```text
<h1>Recette</h1>
<h1>Bienvenue</h1>
```

```bash
curl -s http://localhost:8080 > recette.txt
curl -s http://localhost:8081 > prod.txt
```

## Vérifier

```bash
dsoxlab check vitrine-helm-release-par-environnement
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
