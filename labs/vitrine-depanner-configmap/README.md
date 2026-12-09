# The vitrine does not start: a missing ConfigMap

When a Pod points at a ConfigMap or a Secret that does not exist, its container never starts. There is no log to read: the answer is in the events.

Related page: [Debug applications](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Before you start

```bash
dsoxlab start vitrine-depanner-configmap
```

The lab opens a terminal in its working directory, on the `vitrine` cluster. Outputs recorded on 9 December 2026 with kind 0.33.0, kubectl 1.36.0 and Kubernetes 1.37.0, on Ubuntu 24.04.5. Your names and durations will differ.

## 1. A Pod that never starts

You work in a separate namespace, `essai`. Create a Pod whose password comes from a Secret that does not exist:

```bash
kubectl create namespace essai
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
kubectl -n essai apply -f lecteur.yaml
kubectl -n essai get pod lecteur
```

```text
NAME      READY   STATUS                       RESTARTS   AGE
lecteur   0/1     CreateContainerConfigError   0          8s
```

Try the logs. They refuse, because the container never started:

```bash
kubectl -n essai logs lecteur
```

```text
Error from server (BadRequest): container "web" in pod "lecteur" is waiting to start: CreateContainerConfigError
```

The reason is in the events. `kubectl events` lists them for one object:

```bash
kubectl -n essai events --for pod/lecteur
```

```text
LAST SEEN           TYPE      REASON      OBJECT        MESSAGE
8s                  Normal    Scheduled   Pod/lecteur   Successfully assigned essai/lecteur to vitrine-worker
6s (x2 over 7s)     Normal    Pulled      Pod/lecteur   Container image "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb" already present on machine and can be accessed by the pod
6s (x2 over 7s)     Warning   Failed      Pod/lecteur   Error: secret "acces-absent" not found
```

`kubectl -n essai describe pod lecteur` shows the same events in its `Events:` section.

The `Failed` line names the missing object. Clean up:

```bash
kubectl delete namespace essai
rm lecteur.yaml
```

## 2. Repair the vitrine

A vitrine in the namespace `depanner-configmap` does not start. `dsoxlab start` already points your terminal at it. If you changed context since, run `kubectl config set-context --current --namespace=depanner-configmap`.

1. Look at its Pod, then try `kubectl logs` on it.
2. Find the error in the events and write it on one line in `diagnostic.txt`.
3. Repair `app.yaml`, then apply it again.

A repair made only with `kubectl edit` is not accepted: the file must be right.

## Check

```bash
dsoxlab check vitrine-depanner-configmap
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
