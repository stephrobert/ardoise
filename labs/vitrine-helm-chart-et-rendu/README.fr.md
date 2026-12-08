# Compléter le chart et afficher le rendu

Pour livrer la même application avec des réglages différents, on écrit un modèle et des réglages à part.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-helm-chart-et-rendu
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

Helm 4.3.3 est nécessaire : `helm version` doit afficher `v4.`.

```bash
helm version
```

```text
version.BuildInfo{Version:"v4.3.3", ... KubeClientVersion:"v1.37"}
```

## 1. Vérifier le cluster visé

```bash
kubectl config current-context
```

```text
kind-vitrine
```

## 2. Découvrir le chart

Un chart est un dossier de manifestes à trous. `ls -R` liste aussi les sous-dossiers.

```bash
ls -R vitrine
```

```text
vitrine:
Chart.yaml
templates
values-prod.yaml
values-recette.yaml
values.yaml

vitrine/templates:
app.yaml
```

`templates/app.yaml` est votre manifeste de la vitrine. Les fichiers `values` contiennent les réglages : `message`, `replicas`, `image`.

## 3. Percer les trous

Avec `nano vitrine/templates/app.yaml`, remplacez les valeurs écrites en dur :

```yaml
replicas: {{ .Values.replicas }}
image: {{ .Values.image }}
<h1>{{ .Values.message }}</h1>
message: {{ .Values.message }}
```

Le message apparaît à deux endroits : remplacez les deux. Gardez les espaces en début de ligne.

## 4. Afficher le rendu

```bash
helm template vitrine ./vitrine -f vitrine/values-prod.yaml
```

```text
---
# Source: vitrine/templates/app.yaml
apiVersion: v1
kind: ConfigMap
...
    <h1>Bienvenue</h1>
...
kind: Service
...
kind: Deployment
...
  replicas: 3
...
```

Helm a rempli les trous. Les objets sont les mêmes que dans votre `app.yaml`, dans un autre ordre. Essayez avec `values-recette.yaml`, puis enregistrez le rendu de production :

```bash
helm template vitrine ./vitrine -f vitrine/values-prod.yaml > rendu.yaml
```

Rien n'a été envoyé au cluster : `helm list -A` n'affiche aucune release.

```bash
helm list -A
```

## Vérifier

```bash
dsoxlab check vitrine-helm-chart-et-rendu
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
