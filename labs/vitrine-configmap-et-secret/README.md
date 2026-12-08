# Take the message out of the image

Changing a text should not require building a new image.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-configmap-et-secret
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

## 1. Put the page in a ConfigMap

A ConfigMap keeps settings outside the image.

Open the file with `nano app.yaml`, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`. In YAML, leading spaces matter.

Add at the end:

```yaml
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: vitrine-page
data:
  index.html: |
    <h1>Bienvenue</h1>
  message: Bienvenue
```

Then, in the Deployment, under `ports:`, add `env` and `volumeMounts` to the container, and `volumes` at the same level as `containers`:

```yaml
          ports:
            - containerPort: 80
          env:
            - name: MESSAGE
              valueFrom:
                configMapKeyRef:
                  name: vitrine-page
                  key: message
          volumeMounts:
            - name: page
              mountPath: /usr/share/nginx/html
      volumes:
        - name: page
          configMap:
            name: vitrine-page
```

```bash
kubectl apply -f app.yaml
kubectl rollout status deployment/vitrine
```

In a **second terminal**, open the tunnel and leave it running:

```bash
kubectl port-forward svc/vitrine 8080:80
```

```text
Forwarding from 127.0.0.1:8080 -> 80
Forwarding from [::1]:8080 -> 80
```

```bash
curl -s http://localhost:8080
```

```text
<h1>Bienvenue</h1>
```

## 2. Change the message

In the ConfigMap, replace **both** `Bienvenue` with `Bonjour`, then apply. Wait: updating the file in the container took 55 seconds on our machine.

```bash
kubectl apply -f app.yaml
curl -s http://localhost:8080
```

```text
<h1>Bonjour</h1>
```

```bash
curl -s http://localhost:8080 > page.txt
```

## 3. The variable did not follow

```bash
kubectl exec deploy/vitrine -- printenv MESSAGE
kubectl exec deploy/vitrine -- printenv MESSAGE > avant.txt
```

```text
Bienvenue
```

`kubectl exec` runs a command in a Pod. A variable is read only at startup. Restart the Pods:

```bash
kubectl rollout restart deployment/vitrine
kubectl rollout status deployment/vitrine
kubectl exec deploy/vitrine -- printenv MESSAGE
kubectl exec deploy/vitrine -- printenv MESSAGE > apres.txt
```

```text
Bonjour
```

## 4. Read a Secret

The value below is fake. Never put a real password in a test.

```bash
kubectl create secret generic vitrine-acces --from-literal=motdepasse=valeur-factice
kubectl get secret vitrine-acces -o jsonpath='{.data.motdepasse}'
```

```text
secret/vitrine-acces created
dmFsZXVyLWZhY3RpY2U=
```

`-o jsonpath` shows a single field. These letters are base64, which anyone can decode:

```bash
kubectl get secret vitrine-acces -o jsonpath='{.data.motdepasse}' | base64 -d > secret.txt
cat secret.txt
```

```text
valeur-factice
```

The `|` passes the output of the first command to the second. A Secret is encoded, not encrypted.

## Check

```bash
dsoxlab check vitrine-configmap-et-secret
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
