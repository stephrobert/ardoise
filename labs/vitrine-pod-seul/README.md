# A Pod on its own does not come back

You run the vitrine in a Pod, with nothing around it, then delete it.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-pod-seul
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

## 1. Run the vitrine on its own

A Pod is what Kubernetes runs: most often a single container. The image is named by tag and digest.

```bash
kubectl run vitrine \
  --image=nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea
```

```text
pod/vitrine created
```

```bash
kubectl get pods -o wide
```

```text
NAME      READY   STATUS    RESTARTS   AGE   IP           NODE             ...
vitrine   1/1     Running   0          7s    10.244.1.2   vitrine-worker   ...
```

`-o wide` adds columns: `IP`, the address of this Pod, and `NODE`, the chosen node. While `STATUS` is not `Running`, run it again. Then keep the output:

```bash
kubectl get pods -o wide > pod.txt
```

## 2. Delete it

Before running it, predict: will it come back?

```bash
kubectl delete pod vitrine
kubectl get pods
```

```text
pod "vitrine" deleted from vitrine namespace
No resources found in vitrine namespace.
```

It does not come back. Nothing was in charge of recreating it.

## Check

```bash
dsoxlab check vitrine-pod-seul
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
