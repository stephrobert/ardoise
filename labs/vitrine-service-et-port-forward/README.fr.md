# Joindre la vitrine par un Service

Chaque Pod a une adresse qui change. Le Service donne une adresse fixe devant eux.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-service-et-port-forward
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

La vitrine tourne déjà avec trois Pods, décrits par `app.yaml`.

## 1. Lire les labels

```bash
kubectl get pods --show-labels
```

```text
NAME                      READY   STATUS    RESTARTS   AGE   LABELS
vitrine-5769966d8-lbwjg   1/1     Running   0          2s    app=vitrine,pod-template-hash=5769966d8,...
...
```

Un label est une étiquette. Le Service trouvera les Pods qui portent `app=vitrine`.

## 2. Ajouter le Service

Ouvrez le fichier avec `nano app.yaml`, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X`. En YAML, les espaces en début de ligne comptent.

Ajoutez ces lignes à la fin du fichier. Les trois tirets séparent deux objets.

```yaml
---
apiVersion: v1
kind: Service
metadata:
  name: vitrine
spec:
  selector:
    app: vitrine
  ports:
    - port: 80
      targetPort: 80
  type: ClusterIP
```

```bash
kubectl apply -f app.yaml
kubectl get svc,endpointslices
```

```text
NAME              TYPE        CLUSTER-IP    EXTERNAL-IP   PORT(S)   AGE
service/vitrine   ClusterIP   10.96.22.12   <none>        80/TCP    3s

NAME                                           ADDRESSTYPE   PORTS   ENDPOINTS                          AGE
endpointslice.discovery.k8s.io/vitrine-swxxx   IPv4          80      10.244.1.7,10.244.2.4,10.244.1.8   3s
```

`CLUSTER-IP` est l'adresse stable. `ENDPOINTS` liste les adresses des Pods.

## 3. Changer le nombre de Pods

Dans `app.yaml`, mettez `replicas: 1`, appliquez et relisez. Puis remettez `3`.

```bash
kubectl apply -f app.yaml
kubectl get svc,endpointslices
```

```text
service/vitrine   ClusterIP   10.96.22.12   ...
endpointslice.discovery.k8s.io/vitrine-swxxx   IPv4   80   10.244.2.4
```

L'adresse du Service ne bouge pas. La liste raccourcit puis s'allonge.

## 4. Casser le selector

Dans le Service, écrivez `app: vitrne` (sans le `i`), puis :

```bash
kubectl apply -f app.yaml
kubectl get endpointslices
```

```text
service/vitrine configured
NAME            ADDRESSTYPE   PORTS     ENDPOINTS   AGE
vitrine-swxxx   IPv4          <unset>   <unset>     24s
```

Aucune erreur, et pourtant plus aucune adresse. Gardez la preuve, puis corrigez le selector et appliquez.

```bash
kubectl get endpointslices > casse.txt
```

## 5. Ouvrir la vitrine

Dans un **second terminal**, ouvrez le passage et laissez-le tourner :

```bash
kubectl port-forward svc/vitrine 8080:80
```

```text
Forwarding from 127.0.0.1:8080 -> 80
Forwarding from [::1]:8080 -> 80
```

Dans le terminal du lab :

```bash
curl -sI http://localhost:8080
curl -sI http://localhost:8080 > reponse.txt
```

```text
HTTP/1.1 200 OK
Server: nginx/1.29.8
...
```

Ouvrez aussi `http://localhost:8080` dans le navigateur. `Ctrl+C` ferme le passage.

## Vérifier

```bash
dsoxlab check vitrine-service-et-port-forward
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
