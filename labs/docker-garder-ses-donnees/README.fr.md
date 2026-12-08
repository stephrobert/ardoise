# Garder les données d'un conteneur

Vous supprimez un conteneur et vous le recréez. Que reste-t-il de ce qu'il avait écrit ?

Page associée : [documentation Docker](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/volumes/).

## 🔧 Avant de commencer

```bash
dsoxlab start docker-garder-ses-donnees
```

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos identifiants et vos dates seront différents.

## 1. Supprimer perd les fichiers

`touch` crée un fichier vide, `ls` liste un dossier.

```bash
docker run -d --name essai-note alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-note touch /srv/note.txt
docker exec essai-note ls /srv
```

```text
note.txt
```

Supprimez le conteneur, recréez-le à partir de la même image, et regardez :

```bash
docker rm -f essai-note
docker run -d --name essai-note alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-note ls /srv
```

Rien ne s'affiche : le fichier est parti avec l'ancien conteneur.

## 2. Ranger les fichiers dans un volume

Un volume est un espace géré par Docker, en dehors du conteneur. `-v essai-donnees:/srv` monte le volume `essai-donnees` sur `/srv`, et le crée au besoin.

```bash
docker rm -f essai-note
docker run -d --name essai-note -v essai-donnees:/srv alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-note touch /srv/note.txt
docker rm -f essai-note
docker volume ls
```

```text
DRIVER    VOLUME NAME
...
local     essai-donnees
```

Le volume survit au conteneur. D'autres volumes peuvent figurer dans la liste. Recréez le conteneur :

```bash
docker run -d --name essai-note -v essai-donnees:/srv alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-note ls /srv
```

```text
note.txt
```

## 3. Supprimer un volume

```bash
docker volume rm essai-donnees
```

```text
Error response from daemon: remove essai-donnees: volume is in use - [f217dde6ac91...]
```

Un volume utilisé ne se supprime pas. Retirez d'abord le conteneur. Après `volume rm`, les fichiers sont perdus pour de bon.

## 🧹 Nettoyage

```bash
docker rm -f essai-note
docker volume rm essai-donnees
```

## 🎯 Le challenge

Retrouver des données, et supprimer un conteneur sans perdre les siennes.

```bash
dsoxlab challenge docker-garder-ses-donnees
dsoxlab check docker-garder-ses-donnees
```
