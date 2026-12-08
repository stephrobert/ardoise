# Se parler par son nom

Un conteneur doit en joindre un autre. Quelle adresse lui donner ? Son nom, à condition d'être sur le bon réseau.

Page associée : [documentation Docker](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/network/).

## 🔧 Avant de commencer

```bash
dsoxlab start docker-reseau-dedie
```

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos identifiants et vos dates seront différents.

## 1. Sur le réseau par défaut

Lancez un serveur web et un client. `wget` va chercher une page, `-qO-` l'affiche.

```bash
docker run -d --name essai-web nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker run -d --name essai-client alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-client wget -qO- http://essai-web
```

```text
wget: bad address 'essai-web'
```

Le client ne sait pas qui est `essai-web` : le réseau par défaut ne traduit pas les noms de conteneurs.

## 2. Créer son réseau

```bash
docker network create essai-reseau
docker network connect essai-reseau essai-web
docker network connect essai-reseau essai-client
docker exec essai-client wget -qO- http://essai-web
```

```text
<!DOCTYPE html>
...
<h1>Welcome to nginx!</h1>
...
```

Sur un réseau que vous créez, un conteneur se joint par son nom. Aucun port n'a été publié : les deux conteneurs se parlent entre eux.

Pour lancer un conteneur directement sur un réseau, ajoutez `--network <réseau>` à `docker run`.

## 3. Supprimer le réseau

```bash
docker network rm essai-reseau
```

```text
Error response from daemon: error while removing network: network essai-reseau has active endpoints (...)
```

Retirez d'abord les conteneurs branchés dessus.

## 🧹 Nettoyage

```bash
docker rm -f essai-web essai-client
docker network rm essai-reseau
```

## 🎯 Le challenge

Brancher des conteneurs pour qu'ils se trouvent par leur nom.

```bash
dsoxlab challenge docker-reseau-dedie
dsoxlab check docker-reseau-dedie
```
