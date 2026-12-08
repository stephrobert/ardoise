# Tag, digest et latest

Deux conteneurs lancés sous le même nom d'image peuvent exécuter deux versions différentes.

Page associée : [documentation Docker](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epingler-et-livrer-hors-ligne/).

## 🔧 Avant de commencer

```bash
dsoxlab start docker-image-tag-et-digest
```

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos identifiants et vos dates seront différents.

## 1. Lire le digest d'une image

Le tag (`1.29.8`) est une étiquette. Le digest est une empreinte calculée sur le contenu.

```bash
docker pull nginx:1.29.8
docker images --digests nginx
```

```text
REPOSITORY   TAG       DIGEST            IMAGE ID       ...
nginx        1.29.8    sha256:1881968aff6f...   1881968aff6f   ...
```

Pour désigner exactement ce contenu, écrivez le tag puis `@` et le digest :

```bash
docker run -d --name essai-digest nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea
```

## 2. Déplacer un tag

`docker tag` pose un nom de plus sur une image. Posez `essai-web:prod` sur la 1.29.8 et lancez un conteneur :

Ici, on désigne volontairement l'image par son tag seul : c'est ce qui permet de voir le tag changer de contenu.

```bash
docker tag nginx:1.29.8 essai-web:prod
docker run -d --name essai-ancien -p 8301:80 essai-web:prod
```

Puis déplacez le même nom sur la 1.30.5 et lancez un second conteneur :

```bash
docker pull nginx:1.30.5
docker tag nginx:1.30.5 essai-web:prod
docker run -d --name essai-neuf -p 8302:80 essai-web:prod
```

```bash
curl -sI http://localhost:8301
curl -sI http://localhost:8302
```

```text
HTTP/1.1 200 OK
Server: nginx/1.29.8
...
HTTP/1.1 200 OK
Server: nginx/1.30.5
...
```

Même nom, deux versions. Le premier conteneur n'a pas changé : une image ne se remplace pas sous un conteneur déjà créé.

```bash
docker ps --filter name=essai-
```

```text
CONTAINER ID   IMAGE            ...   NAMES
2f4c1bb77296   essai-web:prod   ...   essai-neuf
7afc73e46687   1881968aff6f     ...   essai-ancien
6107513e121b   nginx:1.29.8     ...   essai-digest
```

Pour l'ancien conteneur, Docker n'affiche plus le nom, qui désigne désormais autre chose, mais l'identifiant de son image.

```bash
docker rmi essai-web:prod
```

```text
Untagged: essai-web:prod
```

Seul le nom est retiré : l'image reste, sous `nginx:1.30.5`.

## 3. Ce que cache `latest`

**Contre-exemple, à ne pas reproduire en production.** `latest` est un tag comme un autre, que l'éditeur déplace. Son nom ne dit aucune version : il faut la demander à l'image. `--rm` supprime le conteneur dès qu'il a fini.

```bash
docker run --rm nginx:latest nginx -v
```

```text
...
nginx version: nginx/1.31.10
```

## 🧹 Nettoyage

```bash
docker rm -f essai-digest essai-ancien essai-neuf
docker rmi nginx:latest
```

## 🎯 Le challenge

Désigner une image sans ambiguïté, et retrouver une version restée en arrière.

```bash
dsoxlab challenge docker-image-tag-et-digest
dsoxlab check docker-image-tag-et-digest
```
