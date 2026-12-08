# Faire connaissance avec le cluster vitrine

Un cluster est un groupe de machines gérées ensemble. Le vôtre tient sur votre poste : vous allez voir de quoi il est fait.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-premier-contact
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

## 1. Vérifier le cluster visé

```bash
kubectl config current-context
```

```text
kind-vitrine
```

`kubectl` envoie vos commandes à ce cluster.

## 2. Lire les nœuds

```bash
kubectl get nodes
```

```text
NAME                    STATUS   ROLES           AGE   VERSION
vitrine-control-plane   Ready    control-plane   30s   v1.37.0
vitrine-worker          Ready    <none>          16s   v1.37.0
vitrine-worker2         Ready    <none>          16s   v1.37.0
```

Un nœud est une machine du cluster. Un control plane décide, deux workers exécutent. Gardez cette sortie : `>` l'écrit dans un fichier au lieu de l'afficher.

```bash
kubectl get nodes > noeuds.txt
```

## 3. Retrouver les nœuds dans Docker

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

Chaque nœud est un conteneur Docker de votre poste.

## 4. Lire les pièces du cluster

`-n kube-system` désigne un namespace, un dossier de rangement du cluster. Celui-ci range les pièces du cluster.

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

Un `0/1` juste après la création est normal : le Pod finit de démarrer. Demandez maintenant à l'API si elle va bien :

```bash
kubectl get --raw /readyz
```

```text
ok
```

## Vérifier

```bash
dsoxlab check vitrine-premier-contact
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
