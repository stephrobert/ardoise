# Describe three Pods and let Kubernetes keep them

Instead of ordering one Pod, you describe what you want. The cluster builds it and keeps it that way.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-deployment
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

The `app.yaml` file is already in your folder. Read it:

```bash
cat app.yaml
```

It asks for three copies (`replicas: 3`) of a Pod labelled `app: vitrine`.

## 1. Look before sending

```bash
kubectl diff -f app.yaml
```

```text
--- /tmp/LIVE-492533730/apps.v1.Deployment.vitrine.vitrine
+++ /tmp/MERGED-349382074/apps.v1.Deployment.vitrine.vitrine
@@ -0,0 +1,41 @@
+apiVersion: apps/v1
+kind: Deployment
...
+  replicas: 3
...
```

Lines with `+` would be added. Nothing is sent yet.

## 2. Apply

```bash
kubectl apply -f app.yaml
```

```text
deployment.apps/vitrine created
```

## 3. Read the objects created

```bash
kubectl get deploy,rs,pods
```

```text
NAME                      READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/vitrine   3/3     3            3           8s

NAME                                DESIRED   CURRENT   READY   AGE
replicaset.apps/vitrine-5769966d8   3         3         3       8s

NAME                          READY   STATUS    RESTARTS   AGE
pod/vitrine-5769966d8-j8fs4   1/1     Running   0          8s
pod/vitrine-5769966d8-n86dz   1/1     Running   0          8s
pod/vitrine-5769966d8-x4h4r   1/1     Running   0          8s
```

The Deployment created a ReplicaSet, which counts the Pods. A Pod name contains the ReplicaSet name.

## 4. Delete a Pod

In a second terminal, watch the Pods (`-w` shows each change, `Ctrl+C` stops):

```bash
kubectl get pods -w
```

In the first one, delete a Pod using **its** name:

```bash
kubectl delete pod vitrine-5769966d8-j8fs4
```

```text
vitrine-5769966d8-j8fs4   1/1     Terminating         0          11s
vitrine-5769966d8-9rt4j   0/1     Pending             0          0s
vitrine-5769966d8-9rt4j   0/1     ContainerCreating   0          0s
vitrine-5769966d8-9rt4j   1/1     Running             0          1s
```

```bash
kubectl describe rs vitrine
```

```text
Events:
  Type    Reason            Age   From                   Message
  Normal  SuccessfulCreate  20s   replicaset-controller  Created pod: vitrine-5769966d8-x4h4r
  Normal  SuccessfulCreate  20s   replicaset-controller  Created pod: vitrine-5769966d8-n86dz
  Normal  SuccessfulCreate  20s   replicaset-controller  Created pod: vitrine-5769966d8-j8fs4
  Normal  SuccessfulCreate  9s    replicaset-controller  Created pod: vitrine-5769966d8-9rt4j
```

The last line is the replacement: a new Pod, with another name.

## 5. Change the number by hand

```bash
kubectl scale deployment vitrine --replicas=5
kubectl get pods
```

```text
NAME                      READY   STATUS    RESTARTS   AGE
vitrine-5769966d8-477gs   1/1     Running   0          8s
vitrine-5769966d8-69mth   1/1     Running   0          21s
vitrine-5769966d8-gc9wk   1/1     Running   0          21s
vitrine-5769966d8-k6vwb   1/1     Running   0          8s
vitrine-5769966d8-m7nr7   1/1     Running   0          21s
```

Five Pods. Apply the file again, which still says 3:

```bash
kubectl apply -f app.yaml
kubectl get pods
```

```text
deployment.apps/vitrine configured
NAME                      READY   STATUS    RESTARTS   AGE
vitrine-5769966d8-9rt4j   1/1     Running   0          21s
vitrine-5769966d8-n86dz   1/1     Running   0          32s
vitrine-5769966d8-x4h4r   1/1     Running   0          32s
```

The file won. Change the file, not the cluster by hand.

## Check

```bash
dsoxlab check vitrine-deployment
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
