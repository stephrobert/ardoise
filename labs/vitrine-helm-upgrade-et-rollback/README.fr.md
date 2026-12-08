# Mettre à jour, revenir, puis corriger le fichier

Chaque mise à jour d'une release est numérotée, et on peut revenir à un numéro.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-helm-upgrade-et-rollback
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

Helm 4.3.3 est nécessaire : `helm version` doit afficher `v4.`.

La production est déjà installée, en révision 1.

## 1. Changer le message

Dans `vitrine/values-prod.yaml`, écrivez `message: Bienvenue, version 2`, puis :

```bash
helm upgrade vitrine-prod ./vitrine -n prod -f vitrine/values-prod.yaml
```

```text
Release "vitrine-prod" has been upgraded. Happy Helming!
...
REVISION: 2
DESCRIPTION: Upgrade complete
```

Seule la ConfigMap change : les Pods ne redémarrent pas. La page se met à jour au bout d'environ une minute.

## 2. Lire l'historique

```bash
helm history vitrine-prod -n prod
```

```text
REVISION   UPDATED    STATUS       CHART           DESCRIPTION
1          ...        superseded   vitrine-0.1.0   Install complete
2          ...        deployed     vitrine-0.1.0   Upgrade complete
```

## 3. Casser la production

Dans le même fichier, remplacez le digest de l'image par 64 zéros, relancez l'upgrade et attendez une minute :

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

Helm annonce `deployed` alors que le nouveau Pod échoue : il a envoyé les manifestes, il n'a pas attendu. Les anciens Pods servent toujours.

```bash
kubectl get pods -n prod > panne.txt
```

## 4. Revenir en arrière

La révision 2 était saine :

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

Le rollback crée une révision de plus. Mais votre fichier est resté faux :

```bash
grep image vitrine/values-prod.yaml
```

```text
image: nginx:1.30.5@sha256:0000000000000000000000000000000000000000000000000000000000000000
```

## 5. Corriger le fichier

Remettez le bon digest :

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

## Vérifier

```bash
dsoxlab check vitrine-helm-upgrade-et-rollback
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
