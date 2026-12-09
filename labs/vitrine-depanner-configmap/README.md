# The vitrine does not start: a missing ConfigMap

When a Pod points at a ConfigMap or a Secret that does not exist, its container never starts. There is no log to read: the answer is in the events.

Related page: [Debug applications](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Before you start

```bash
dsoxlab start vitrine-depanner-configmap
```

The lab opens a terminal in its working directory, on the `vitrine` cluster. Outputs recorded on 9 December 2026 with kind 0.33.0, kubectl 1.36.0 and Kubernetes 1.37.0, on Ubuntu 24.04.5. Your names and durations will differ.

## 1. A Pod that never starts

You work in a separate namespace, `essai`. The Pod below reads a password from a Secret that does not exist:

```bash
cat > lecteur.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: lecteur
spec:
  containers:
    - name: web
      image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
      env:
        - name: MOT_DE_PASSE
          valueFrom:
            secretKeyRef:
              name: acces-absent
              key: motdepasse
EOF
kubectl create namespace essai
kubectl -n essai apply -f lecteur.yaml
```

Wait 10 seconds. Before you look, write down what you expect in the `STATUS` column: will the Pod run, or not?

```bash
kubectl -n essai get pods
```

```text
NAME      READY   STATUS                       RESTARTS   AGE
lecteur   0/1     CreateContainerConfigError   0          10s
```

The container never started. Read the events. Complete the name of the Pod:

```bash
kubectl -n essai events --for pod/____
```

```text
LAST SEEN          TYPE      REASON      OBJECT        MESSAGE
10s                Normal    Scheduled   Pod/lecteur   Successfully assigned essai/lecteur to vitrine-worker
9s (x2 over 10s)   Normal    Pulled      Pod/lecteur   Container image "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb" already present on machine and can be accessed by the pod
9s (x2 over 10s)   Warning   Failed      Pod/lecteur   Error: secret "acces-absent" not found
```

The `Failed` line names the missing object. A container that never started has no log, so `kubectl logs` can only refuse:

```bash
kubectl -n essai logs lecteur
```

```text
Error from server (BadRequest): container "web" in pod "lecteur" is waiting to start: CreateContainerConfigError
```

Create the missing Secret. Complete the type of object, then wait 15 seconds and look at the Pod again:

```bash
kubectl -n essai create ____ generic acces-absent --from-literal=motdepasse=ouvre-toi
kubectl -n essai get pods
```

```text
NAME      READY   STATUS    RESTARTS   AGE
lecteur   1/1     Running   0          25s
```

Kubernetes retries by itself once the object exists: you did not touch the Pod. Clean up:

```bash
kubectl delete namespace essai
rm lecteur.yaml
```

## 2. Repair the vitrine

A vitrine in the namespace `depanner-configmap` does not start. `dsoxlab start` already points your terminal at it. If you changed context since, run `kubectl config set-context --current --namespace=depanner-configmap`.

1. Read in this order: `kubectl get pods`, `kubectl events --for pod/<name>`, then `kubectl logs`, which refuses here. Check the context only if the vitrine does not appear in the list.
2. Write the error on one line in `diagnostic.txt`.
3. Repair `app.yaml`, then apply it again.

A repair made only with `kubectl edit` is not accepted: the file must be right.

## Check

```bash
dsoxlab check vitrine-depanner-configmap
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
