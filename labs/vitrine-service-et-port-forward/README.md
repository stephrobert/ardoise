# Reach the vitrine through a Service

Each Pod has an address that changes. A Service puts a fixed address in front of them.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-service-et-port-forward
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

The vitrine already runs with three Pods, described by `app.yaml`.

## 1. Read the labels

```bash
kubectl get pods --show-labels
```

```text
NAME                      READY   STATUS    RESTARTS   AGE   LABELS
vitrine-5769966d8-lbwjg   1/1     Running   0          2s    app=vitrine,pod-template-hash=5769966d8,...
...
```

A label is a tag. The Service will find the Pods tagged `app=vitrine`.

## 2. Add the Service

Open the file with `nano app.yaml`, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`. In YAML, leading spaces matter.

Add these lines at the end of the file. The three dashes separate two objects.

```yaml
---
apiVersion: v1
kind: Service
metadata:
  name: vitrine
spec:
  selector:
    app: vitrine
  ports:
    - port: 80
      targetPort: 80
  type: ClusterIP
```

```bash
kubectl apply -f app.yaml
kubectl get svc,endpointslices
```

```text
NAME              TYPE        CLUSTER-IP    EXTERNAL-IP   PORT(S)   AGE
service/vitrine   ClusterIP   10.96.22.12   <none>        80/TCP    3s

NAME                                           ADDRESSTYPE   PORTS   ENDPOINTS                          AGE
endpointslice.discovery.k8s.io/vitrine-swxxx   IPv4          80      10.244.1.7,10.244.2.4,10.244.1.8   3s
```

`CLUSTER-IP` is the stable address. `ENDPOINTS` lists the Pod addresses.

## 3. Change the number of Pods

In `app.yaml`, set `replicas: 1`, apply and read again. Then put `3` back.

```bash
kubectl apply -f app.yaml
kubectl get svc,endpointslices
```

```text
service/vitrine   ClusterIP   10.96.22.12   ...
endpointslice.discovery.k8s.io/vitrine-swxxx   IPv4   80   10.244.2.4
```

The Service address does not move. The list shrinks, then grows.

## 4. Break the selector

In the Service, write `app: vitrne` (no `i`), then:

```bash
kubectl apply -f app.yaml
kubectl get endpointslices
```

```text
service/vitrine configured
NAME            ADDRESSTYPE   PORTS     ENDPOINTS   AGE
vitrine-swxxx   IPv4          <unset>   <unset>     24s
```

No error, yet no address at all. Keep the proof, then fix the selector and apply.

```bash
kubectl get endpointslices > casse.txt
```

## 5. Open the vitrine

In a **second terminal**, open the tunnel and leave it running:

```bash
kubectl port-forward svc/vitrine 8080:80
```

```text
Forwarding from 127.0.0.1:8080 -> 80
Forwarding from [::1]:8080 -> 80
```

In the lab terminal:

```bash
curl -sI http://localhost:8080
curl -sI http://localhost:8080 > reponse.txt
```

```text
HTTP/1.1 200 OK
Server: nginx/1.29.8
...
```

Also open `http://localhost:8080` in your browser. `Ctrl+C` closes the tunnel.

## Check

```bash
dsoxlab check vitrine-service-et-port-forward
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
