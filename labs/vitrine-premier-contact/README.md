# Meet the vitrine cluster

A cluster is a group of machines managed together. Yours fits on your workstation: you will see what it is made of.

Related page: [Kubernetes fundamentals](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Before you start

```bash
dsoxlab start vitrine-premier-contact
```

The lab opens a terminal in its working directory. The first time, creating the cluster takes one or two minutes.
Outputs recorded with kind 0.33.0, kubectl 1.37.3 and Kubernetes 1.37.0, on 8 December 2026. Your names and durations will differ.

## 1. Check which cluster you target

```bash
kubectl config current-context
```

```text
kind-vitrine
```

`kubectl` sends your commands to this cluster.

## 2. Read the nodes

```bash
kubectl get nodes
```

```text
NAME                    STATUS   ROLES           AGE   VERSION
vitrine-control-plane   Ready    control-plane   30s   v1.37.0
vitrine-worker          Ready    <none>          16s   v1.37.0
vitrine-worker2         Ready    <none>          16s   v1.37.0
```

A node is a machine of the cluster. One control plane decides, two workers run. Keep this output: `>` writes it to a file instead of showing it.

```bash
kubectl get nodes > noeuds.txt
```

## 3. Find the nodes in Docker

```bash
docker ps
docker ps > conteneurs.txt
```

```text
CONTAINER ID   IMAGE                  ...   PORTS                       NAMES
06e7c18bc89b   kindest/node:v1.37.0   ...                               vitrine-worker
c650f891e67e   kindest/node:v1.37.0   ...                               vitrine-worker2
e934114afad6   kindest/node:v1.37.0   ...   127.0.0.1:41495->6443/tcp   vitrine-control-plane
```

Each node is a Docker container on your workstation.

## 4. Read the parts of the cluster

`-n kube-system` names a namespace, a folder inside the cluster. This one holds the parts of the cluster.

```bash
kubectl get pods -n kube-system
kubectl get pods -n kube-system > systeme.txt
```

```text
NAME                                            READY   STATUS    RESTARTS   AGE
coredns-559f6c778d-bj6bv                        0/1     Running   0          20s
coredns-559f6c778d-ckjmj                        1/1     Running   0          20s
etcd-vitrine-control-plane                      1/1     Running   0          28s
kindnet-95lks                                   1/1     Running   0          21s
...
kube-apiserver-vitrine-control-plane            1/1     Running   0          28s
kube-controller-manager-vitrine-control-plane   1/1     Running   0          28s
kube-proxy-6qcdk                                1/1     Running   0          16s
...
kube-scheduler-vitrine-control-plane            1/1     Running   0          28s
```

A `0/1` right after creation is normal: the Pod is still starting. Now ask the API how it is:

```bash
kubectl get --raw /readyz
```

```text
ok
```

## Check

```bash
dsoxlab check vitrine-premier-contact
```

`exit` closes the lab terminal. **Do not delete the `vitrine` cluster**: you use it all day.
