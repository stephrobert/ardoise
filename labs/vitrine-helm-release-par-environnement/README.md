# One chart, two releases

The same chart, installed twice with different settings.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-helm-release-par-environnement
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

Helm 4.3.3 is used: `helm version` must show `v4.`.

## 1. Install staging

A **release** is one installation of the chart. `-n` picks the namespace, `--create-namespace` creates it, `-f` gives the settings.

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

## 2. Install production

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

## 3. Find what is installed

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

One Pod in staging, three in production.

## 4. Compare the two pages

Open two more terminals, one tunnel in each, on two different ports:

```bash
kubectl port-forward -n recette svc/vitrine 8080:80
```

```bash
kubectl port-forward -n prod svc/vitrine 8081:80
```

In the lab terminal:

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

## Check

```bash
dsoxlab check vitrine-helm-release-par-environnement
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
