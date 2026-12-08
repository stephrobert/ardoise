# Upgrade, roll back, then fix the file

Each update of a release is numbered, and you can go back to a number.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-helm-upgrade-et-rollback
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

Helm 4.3.3 is used: `helm version` must show `v4.`.

Production is already installed, at revision 1.

## 1. Change the message

In `vitrine/values-prod.yaml`, write `message: Bienvenue, version 2`, then:

```bash
helm upgrade vitrine-prod ./vitrine -n prod -f vitrine/values-prod.yaml
```

```text
Release "vitrine-prod" has been upgraded. Happy Helming!
...
REVISION: 2
DESCRIPTION: Upgrade complete
```

Only the ConfigMap changes: Pods do not restart. The page updates after about a minute.

## 2. Read the history

```bash
helm history vitrine-prod -n prod
```

```text
REVISION   UPDATED    STATUS       CHART           DESCRIPTION
1          ...        superseded   vitrine-0.1.0   Install complete
2          ...        deployed     vitrine-0.1.0   Upgrade complete
```

## 3. Break production

In the same file, replace the image digest with 64 zeros, upgrade again and wait a minute:

```bash
helm upgrade vitrine-prod ./vitrine -n prod -f vitrine/values-prod.yaml
kubectl get pods -n prod
```

```text
STATUS: deployed
REVISION: 3
...
vitrine-6957d98d8b-b9nlv   1/1     Running        0          2m30s
...
vitrine-78b4877d7d-t2sm8   0/1     ErrImagePull   0          60s
```

Helm says `deployed` while the new Pod fails: it sent the manifests and did not wait. The old Pods still serve.

```bash
kubectl get pods -n prod > panne.txt
```

## 4. Roll back

Revision 2 was healthy:

```bash
helm rollback vitrine-prod 2 -n prod
helm history vitrine-prod -n prod
```

```text
Rollback was a success! Happy Helming!
...
2   ...   superseded   Upgrade complete
3   ...   superseded   Upgrade complete
4   ...   deployed     Rollback to 2
```

The rollback creates one more revision. Your file is still wrong, though:

```bash
grep image vitrine/values-prod.yaml
```

```text
image: nginx:1.30.5@sha256:0000000000000000000000000000000000000000000000000000000000000000
```

## 5. Fix the file

Put the right digest back:

```yaml
image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```bash
helm upgrade vitrine-prod ./vitrine -n prod -f vitrine/values-prod.yaml
helm history vitrine-prod -n prod
```

```text
...
4   ...   superseded   Rollback to 2
5   ...   deployed     Upgrade complete
```

## Check

```bash
dsoxlab check vitrine-helm-upgrade-et-rollback
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
