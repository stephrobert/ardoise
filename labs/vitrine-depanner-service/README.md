# The vitrine runs but nobody reaches it: an empty Service

A Service sends traffic to the Pods whose labels match its `selector`. If none match, the Pods can be perfectly healthy and the Service still has no address to send to.

Related page: [Debug applications](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Before you start

```bash
dsoxlab start vitrine-depanner-service
```

The lab opens a terminal in its working directory, on the `vitrine` cluster. Outputs recorded on 9 December 2026 with kind 0.33.0, kubectl 1.36.0 and Kubernetes 1.37.0, on Ubuntu 24.04.5. Your names and durations will differ.

## 1. A Service with no endpoint

You work in a separate namespace, `essai`. Start a Pod labelled `menu=soir`, and a Service that looks for `menu=midi`:

```bash
kubectl create namespace essai
kubectl -n essai run plat --image=nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb --labels=menu=soir
kubectl -n essai wait --for=condition=Ready pod/plat --timeout=90s
kubectl -n essai create service clusterip carte --tcp=80:80 --dry-run=client -o yaml | sed 's/app: carte/menu: midi/' | kubectl -n essai apply -f -
kubectl -n essai get endpointslices
```

```text
NAME          ADDRESSTYPE   PORTS     ENDPOINTS   AGE
carte-p5lvz   IPv4          <unset>   <unset>     3s
```

No error, and no address. Put the labels next to the selector:

```bash
kubectl -n essai get pods --show-labels
```

```text
NAME   READY   STATUS    RESTARTS   AGE   LABELS
plat   1/1     Running   0          3s    menu=soir,topology.kubernetes.io/zone=zone-a
```

The Pod says `soir`, the Service looks for `midi`. Here it is simpler to change the Pod's label:

```bash
kubectl -n essai label pod plat menu=midi --overwrite
kubectl -n essai get endpointslices
```

```text
NAME          ADDRESSTYPE   PORTS   ENDPOINTS    AGE
carte-p5lvz   IPv4          80      10.244.2.5   6s
```

Clean up:

```bash
kubectl delete namespace essai
```

## 2. Repair the vitrine

A vitrine in the namespace `depanner-service` has Pods that are Running, and still the vitrine is not reachable. `dsoxlab start` already points your terminal at it. If you changed context since, run `kubectl config set-context --current --namespace=depanner-service`.

1. Look at its endpoints and at the labels of its Pods.
2. Write on one line in `diagnostic.txt` what you see.
3. Repair `app.yaml`, then apply it again.

A repair made only with `kubectl edit` is not accepted: the file must be right.

## Check

```bash
dsoxlab check vitrine-depanner-service
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
