# Ship a new version, break it, come back

You update the vitrine without stopping it, then cause a harmless failure to understand it.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-rolling-update-et-retour
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

## 1. Move to 1.30.5

Open the file with `nano app.yaml`, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`. In YAML, leading spaces matter.

Replace the `image:` line with:

```yaml
          image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```bash
kubectl diff -f app.yaml
kubectl apply -f app.yaml
kubectl rollout status deployment/vitrine
```

```text
deployment.apps/vitrine configured
service/vitrine unchanged
configmap/vitrine-page unchanged
...
Waiting for deployment "vitrine" rollout to finish: 2 out of 3 new replicas have been updated...
...
deployment "vitrine" successfully rolled out
```

Pods are replaced one at a time.

## 2. Read the served version

In a **second terminal**, open the tunnel and leave it running:

```bash
kubectl port-forward svc/vitrine 8080:80
```

```text
Forwarding from 127.0.0.1:8080 -> 80
Forwarding from [::1]:8080 -> 80
```

```bash
curl -sI http://localhost:8080
curl -sI http://localhost:8080 > reponse.txt
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
...
```

## 3. An image that does not exist

Use this digest made of zeros, apply, and wait a minute:

```yaml
          image: nginx:1.30.5@sha256:0000000000000000000000000000000000000000000000000000000000000000
```

```bash
kubectl apply -f app.yaml
kubectl get pods
```

```text
NAME                       READY   STATUS         RESTARTS   AGE
vitrine-6957d98d8b-l9ghb   1/1     Running        0          93s
vitrine-6957d98d8b-qqt6q   1/1     Running        0          101s
vitrine-6957d98d8b-xxv4w   1/1     Running        0          85s
vitrine-78b4877d7d-7h4mp   0/1     ErrImagePull   0          60s
```

`ErrImagePull` and `ImagePullBackOff` are the same failure: the image cannot be pulled. The display alternates.

```bash
kubectl get pods > panne.txt
```

## 4. Read the cause

```bash
kubectl describe pod <nom-du-pod-en-échec>
```

```text
Events:
  Normal   Pulling    ...  Pulling image "nginx:1.30.5@sha256:0000..."
  Warning  Failed     ...  Failed to pull image ...: not found
  Normal   BackOff    ...  Back-off pulling image "nginx:1.30.5@sha256:0000..."
  Warning  Failed     ...  Error: ImagePullBackOff
```

The vitrine still answers: run `curl` again.

## 5. Come back through the file

Put back the right `image:` line from step 1.

```bash
kubectl apply -f app.yaml
kubectl rollout status deployment/vitrine
```

```text
deployment "vitrine" successfully rolled out
```

## Check

```bash
dsoxlab check vitrine-rolling-update-et-retour
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
