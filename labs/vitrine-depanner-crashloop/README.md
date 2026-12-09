# The vitrine restarts in a loop: read the previous logs

`CrashLoopBackOff` means a container starts, stops, and Kubernetes waits longer before each new try. The container usually writes why it stopped, and the previous run's log keeps it.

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
kubectl -n essai get pod court --watch
```

```text
NAME    READY   STATUS              RESTARTS   AGE
court   0/1     ContainerCreating   0          2s
court   0/1     Running             0          5s
court   0/1     CrashLoopBackOff    1 (3s ago) 7s
```

Stop the watch with `Ctrl+C`. About 7 seconds were enough here; with an application that takes time to fail, count more. The line the container wrote is in the previous run's log:

```bash
kubectl -n essai logs court --previous
```

```text
je-pars
```

Clean up:

```bash
kubectl delete namespace essai
```

## 2. Repair the vitrine

A vitrine in the namespace `depanner-crashloop` restarts in a loop. `dsoxlab start` already points your terminal at it. If you changed context since, run `kubectl config set-context --current --namespace=depanner-crashloop`. `args` replaces the default command (`CMD`) of the image. The test accepts `args` without the faulty option, or no `args` at all.

1. Look at its Pod: `RESTARTS` goes up, and the status reads `Error`, then `CrashLoopBackOff`. Do not wait for the second one.
2. Read the cause with `kubectl logs` (or `kubectl logs --previous` for the run before) and write the error line in `diagnostic.txt`.
3. Repair `app.yaml`, then apply it again.

A repair made only with `kubectl edit` is not accepted: the file must be right.

## Check

```bash
dsoxlab check vitrine-depanner-crashloop
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
