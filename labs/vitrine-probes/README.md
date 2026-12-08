# Tell Kubernetes when the vitrine can answer

Two probes, two different effects. You will break each one to recognise it.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-probes
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

A `Running` Pod is not necessarily able to answer. A probe is a test the cluster runs itself.

## 1. Add a readiness probe

Open the file with `nano app.yaml`, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`. In YAML, leading spaces matter.

Under `ports:`, at the same level:

```yaml
          readinessProbe:
            httpGet:
              path: /
              port: 80
```

```bash
kubectl apply -f app.yaml
kubectl rollout status deployment/vitrine
```

## 2. Break it

Change its `port` to `8080`, apply, wait 40 seconds:

```bash
kubectl apply -f app.yaml
kubectl get pods
kubectl get endpointslices
```

```text
NAME                       READY   STATUS    RESTARTS   AGE
vitrine-56759bc799-f9p6s   1/1     Running   0          49s
vitrine-56759bc799-kpdpb   1/1     Running   0          51s
vitrine-56759bc799-m9wcq   1/1     Running   0          50s
vitrine-6f9c6fddf5-9znk4   0/1     Running   0          40s
```

```bash
kubectl describe endpointslices
```

```text
...
  - Addresses:  10.244.1.16
    Conditions:
      Ready:    true
    TargetRef:  Pod/vitrine-56759bc799-rq8jd
...
  - Addresses:  10.244.1.17
    Conditions:
      Ready:    false
    TargetRef:  Pod/vitrine-6f9c6fddf5-z64dt
...
```

The Pod that is not ready is in the list, with `Ready: false`: the Service sends it nothing. The `ENDPOINTS` column alone does not say so.

The new Pod runs but is not ready. The update stops there and the three old ones still serve. The cause is at the bottom of `kubectl describe pod <name>`:

```text
Warning  Unhealthy  ...  Readiness probe failed: Get "http://10.244.2.11:8080/": dial tcp 10.244.2.11:8080: connect: connection refused
```

```bash
kubectl get pods > readiness.txt
```

## 3. Repair

Put `80` back and apply.

## 4. A wrong liveness probe

Add a liveness probe, first correct (port 80), and apply. Then change its port to `8080`.

```yaml
          livenessProbe:
            httpGet:
              path: /
              port: 80
```

```bash
kubectl apply -f app.yaml
kubectl get pods
```

After 45 seconds:

```text
vitrine-778f665b4b-5fjq6   1/1     Running   1 (14s ago)   45s
...
```

`RESTARTS` climbs: Kubernetes restarts the container. After about two and a half minutes, `CrashLoopBackOff` appears:

```text
vitrine-778f665b4b-fw58m   0/1   CrashLoopBackOff   4 (2s ago)    2m33s
```

```bash
kubectl get pods > liveness.txt
```

Note that the three old Pods were replaced: a wrong liveness probe can take the whole application down. Put `80` back and apply.

## Check

```bash
dsoxlab check vitrine-probes
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
