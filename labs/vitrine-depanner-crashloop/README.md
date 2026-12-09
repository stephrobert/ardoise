# The vitrine restarts in a loop: read the previous logs

`CrashLoopBackOff` means a container starts, stops, and Kubernetes waits longer before each new try. The container usually writes why it stopped, and its log keeps it.

Related page: [Debug applications](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/debug-applications/).

## Before you start

```bash
dsoxlab start vitrine-depanner-crashloop
```

The lab opens a terminal in its working directory, on the `vitrine` cluster. Outputs recorded on 9 December 2026 with kind 0.33.0, kubectl 1.36.0 and Kubernetes 1.37.0, on Ubuntu 24.04.5. Your names and durations will differ.

## 1. A container that exits at once

You work in a separate namespace, `essai`. Start a Pod whose command prints a line and stops with an error code:

```bash
kubectl create namespace essai
kubectl -n essai run court --image=busybox:1.37@sha256:bdf57e528e45e4433820e045b29b4597825a1c9e38353532d90a01445013f82e -- sh -c 'echo je-pars; exit 3'
```

Wait about 25 seconds. Before you look, write down what you expect in the `STATUS` and `RESTARTS` columns. Then check:

```bash
kubectl -n essai get pods
```

```text
NAME    READY   STATUS   RESTARTS      AGE
court   0/1     Error    2 (24s ago)   25s
```

The status reads `Error` between two tries, then `CrashLoopBackOff` once the wait grows. Do not wait for the second one: the events already tell the story. Complete the command with the object to read:

```bash
kubectl -n essai events --for ____/court
```

```text
LAST SEEN           TYPE      REASON      OBJECT      MESSAGE
25s                 Normal    Scheduled   Pod/court   Successfully assigned essai/court to vitrine-worker
11s (x3 over 25s)   Normal    Pulled      Pod/court   Container image "busybox:1.37@sha256:bdf57e528e45e4433820e045b29b4597825a1c9e38353532d90a01445013f82e" already present on machine and can be accessed by the pod
11s (x3 over 25s)   Normal    Created     Pod/court   Container created
11s (x3 over 25s)   Normal    Started     Pod/court   Container started
10s (x2 over 23s)   Warning   BackOff     Pod/court   Back-off restarting failed container court in pod court_essai(c800ac6c-7119-40a7-ba82-f667c017ddfd)
```

The container was created and started three times, and the last line says Kubernetes backs off. The events do not say why it stops: the container's log does.

```bash
kubectl -n essai logs court
```

```text
je-pars
```

The exit code is stored in the Pod's status. Complete the path: the last run is in `lastState`, under the key that describes a container that has stopped.

```bash
kubectl -n essai get pod court -o jsonpath='{.status.containerStatuses[0].lastState.____.exitCode}'
```

```text
3
```

Clean up:

```bash
kubectl delete namespace essai
```

## 2. Repair the vitrine

A vitrine in the namespace `depanner-crashloop` restarts in a loop. `dsoxlab start` already points your terminal at it. If you changed context since, run `kubectl config set-context --current --namespace=depanner-crashloop`. `args` replaces the default command (`CMD`) of the image. The test accepts `args` without the faulty option, or no `args` at all.

1. Read in this order: `kubectl get pods` (`RESTARTS` goes up, and the status reads `Error`, then `CrashLoopBackOff`: do not wait for the second one), `kubectl events --for pod/<name>`, then `kubectl logs`. Check the context only if the vitrine does not appear in the list.
2. Write the error line in `diagnostic.txt`.
3. Repair `app.yaml`, then apply it again.

A repair made only with `kubectl edit` is not accepted: the file must be right.

## Check

```bash
dsoxlab check vitrine-depanner-crashloop
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
