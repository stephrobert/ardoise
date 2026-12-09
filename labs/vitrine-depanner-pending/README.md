# The vitrine does not start: read a Pod stuck in Pending

A Pod in `Pending` was accepted by Kubernetes, but no node can run it yet. The reason is written in the Pod's events.

Related pages: [Pods stuck in Pending](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/operer/pods-pending-kubernetes/) and [Debug applications](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Before you start

```bash
dsoxlab start vitrine-depanner-pending
```

The lab opens a terminal in its working directory, on the `vitrine` cluster. Outputs recorded on 9 December 2026 with kind 0.33.0, kubectl 1.36.0 and Kubernetes 1.37.0, on Ubuntu 24.04.5. Your names and durations will differ.

## 1. Read a Pending Pod

You work in a separate namespace, `essai`. The Pod below must ask for 64 units of the resource that counts processors, far more than a node has. Replace `____` with the name of that resource, then run:

```bash
cat > gourmand.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: gourmand
spec:
  containers:
    - name: web
      image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
      resources:
        requests:
          ____: "64"
EOF
kubectl create namespace essai
kubectl -n essai apply -f gourmand.yaml
```

Before the next command, write down what you expect in the `STATUS` column. Then check:

```bash
kubectl -n essai get pod gourmand
```

```text
NAME       READY   STATUS    RESTARTS   AGE
gourmand   0/1     Pending   0          5s
```

The Pod was accepted but nothing runs it. The reason is in its events. Complete the command with the verb that lists events:

```bash
kubectl -n essai ____ --for pod/gourmand
```

```text
LAST SEEN   TYPE      REASON             OBJECT         MESSAGE
5s          Warning   FailedScheduling   Pod/gourmand   0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient cpu. preemption: 0/3 nodes are available: 3 Preemption is not helpful for scheduling.
```

If your line does not name `cpu`, your manifest does not match: read it again. `kubectl describe pod gourmand` shows the same events in its `Events:` section.

Read the line from left to right: no node out of 3 can take the Pod. The control plane refuses ordinary Pods (the taint). The two workers lack the resource named in the line, here `cpu`.

Clean up:

```bash
kubectl delete namespace essai
rm gourmand.yaml
```

## 2. Repair the vitrine

A vitrine in the namespace `depanner-pending` does not start. `dsoxlab start` already points your terminal at it. If you changed context since, run `kubectl config set-context --current --namespace=depanner-pending`. `resources.requests.memory` is the amount of memory the Pod asks the cluster to reserve. The test accepts a request of 1 GiB or less, or no request at all.

1. Read in this order: `kubectl get pods`, then `kubectl events --for pod/<name>`. Check the context only if the vitrine does not appear in the list.
2. Write that reason on one line in `diagnostic.txt`.
3. Repair `app.yaml`, then apply it again.

A repair made only with `kubectl edit` is not accepted: the file must be right.

## Check

```bash
dsoxlab check vitrine-depanner-pending
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
