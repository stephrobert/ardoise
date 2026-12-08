# Complete the chart and render it

To ship the same application with different settings, write one template and keep the settings apart.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-helm-chart-et-rendu
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

Helm 4.3.3 is used: `helm version` must show `v4.`.

```bash
helm version
```

```text
version.BuildInfo{Version:"v4.3.3", ... KubeClientVersion:"v1.37"}
```

## 1. Check which cluster you target

```bash
kubectl config current-context
```

```text
kind-vitrine
```

## 2. Discover the chart

A chart is a folder of manifests with blanks. `ls -R` also lists sub-folders.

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

`templates/app.yaml` is your vitrine manifest. The `values` files hold the settings: `message`, `replicas`, `image`.

## 3. Make the blanks

With `nano vitrine/templates/app.yaml`, replace the hard-coded values:

```yaml
replicas: {{ .Values.replicas }}
image: {{ .Values.image }}
<h1>{{ .Values.message }}</h1>
message: {{ .Values.message }}
```

The message appears twice: replace both. Keep the leading spaces.

## 4. Show the render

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

Helm filled the blanks. The objects are the same as in your `app.yaml`, in another order. Try `values-recette.yaml`, then save the production render:

```bash
helm template vitrine ./vitrine -f vitrine/values-prod.yaml > rendu.yaml
```

Nothing was sent to the cluster: `helm list -A` shows no release.

```bash
helm list -A
```

## Check

```bash
dsoxlab check vitrine-helm-chart-et-rendu
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
