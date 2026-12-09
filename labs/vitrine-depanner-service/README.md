# The vitrine runs but nobody reaches it: an empty Service

A Service sends traffic to the Pods whose labels match its `selector`. If none match, the Pods can be perfectly healthy and the Service still has no address to send to.

Related page: [Debug applications](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Before you start

```bash
dsoxlab start vitrine-depanner-service
```

The lab opens a terminal in its working directory, on the `vitrine` cluster. Outputs recorded on 9 December 2026 with kind 0.33.0, kubectl 1.36.0 and Kubernetes 1.37.0, on Ubuntu 24.04.5. Your names and durations will differ.

## 1. A Service with no endpoint

You work in a separate namespace, `essai`. A Pod `plat` is labelled `menu: soir`, and a Service `carte` looks for `menu: midi`:

```bash
cat > carte.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: plat
  labels:
    menu: soir
spec:
  containers:
    - name: web
      image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
---
apiVersion: v1
kind: Service
metadata:
  name: carte
spec:
  selector:
    menu: midi
  ports:
    - port: 80
      targetPort: 80
EOF
kubectl create namespace essai
kubectl -n essai apply -f carte.yaml
kubectl -n essai wait --for=condition=Ready pod/plat --timeout=90s
```

Before the next commands, write down how many addresses you expect in the `ENDPOINTS` column. Check the Pod first. Complete the option that prints the labels next to the Pods:

```bash
kubectl -n essai get pods --____
```

```text
NAME   READY   STATUS    RESTARTS   AGE   LABELS
plat   1/1     Running   0          1s    menu=soir,topology.kubernetes.io/zone=zone-b
```

The Pod is healthy, so its events and its log have nothing to say. Look at what the Service found:

```bash
kubectl -n essai get endpointslices
```

```text
NAME          ADDRESSTYPE   PORTS     ENDPOINTS   AGE
carte-br65b   IPv4          <unset>   <unset>     1s
```

No error, and no address. Compare the Pod's labels with the Service's selector, which you can read with `kubectl -n essai get service carte -o jsonpath='{.spec.selector}'`.

Fix the Pod's label so that it matches. Complete the value:

```bash
kubectl -n essai label pod plat menu=____ --overwrite
kubectl -n essai get endpointslices
```

```text
NAME          ADDRESSTYPE   PORTS   ENDPOINTS     AGE
carte-br65b   IPv4          80      10.244.1.13   4s
```

Your address and the suffix of the name will differ. If `ENDPOINTS` still shows `<unset>`, the label does not match the selector yet.

Clean up:

```bash
kubectl delete namespace essai
rm carte.yaml
```

## 2. Repair the vitrine

A vitrine in the namespace `depanner-service` has Pods that are Running, and still the vitrine is not reachable. `dsoxlab start` already points your terminal at it. If you changed context since, run `kubectl config set-context --current --namespace=depanner-service`.

1. Read in this order: `kubectl get pods --show-labels`, then `kubectl get endpointslices`. The Pods are Running, so their events and logs have nothing to say here. Check the context only if the vitrine does not appear in the list.
2. Write on one line in `diagnostic.txt` what you see.
3. Repair `app.yaml`, then apply it again.

A repair made only with `kubectl edit` is not accepted: the file must be right.

## Check

```bash
dsoxlab check vitrine-depanner-service
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
