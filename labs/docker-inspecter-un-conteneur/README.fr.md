# Interroger un conteneur en marche

Un conteneur tourne et vous voulez savoir ce qu'il fait. Tout se demande à Docker,
sans arrêter le conteneur. Vous allez poser une question à la fois à un serveur web.

Page associée : [Inspecter un conteneur en marche](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/inspecter-un-conteneur/).

## 🔧 Avant de commencer

```bash
dsoxlab start docker-inspecter-un-conteneur
```

Tout se passe sur votre poste, avec votre Docker. Le conteneur `greffier` sert au challenge : n'y touchez pas pendant le cours.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## ▶️ Lancer un serveur d'essai

```bash
docker run -d --name essai-web -e MODE=demo -p 8099:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

`-e` donne une variable d'environnement. `-p 8099:80` relie le port 8099 de la
machine au port 80 du conteneur.

```bash
curl -I http://localhost:8099
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
...
```

## 📜 1. Qu'a-t-il écrit ?

```bash
docker logs essai-web
```

Vous voyez son démarrage puis chaque visite. Pour la dernière ligne seulement :

```bash
docker logs --tail 1 essai-web
```

```text
172.17.0.1 - - [08/Dec/2026:19:52:01 +0000] "HEAD / HTTP/1.1" 200 0 "-" "curl/8.14.1" "-"
```

## 🚪 2. Sur quel port répond-il ?

```bash
docker port essai-web
```

```text
80/tcp -> 0.0.0.0:8099
80/tcp -> [::]:8099
```

À gauche le port du conteneur, à droite l'adresse et le port de la machine, en IPv4
puis en IPv6.

## 🌐 3. Quelle est son adresse ?

`docker inspect` affiche toute la fiche du conteneur :

```bash
docker inspect essai-web
```

La fiche est longue. Remontez dans le terminal jusqu'à la partie `NetworkSettings`,
presque à la fin. L'adresse est à la ligne `IPAddress` du réseau `bridge`, le réseau
par défaut :

```text
            "Networks": {
                "bridge": {
                    ...
                    "Gateway": "172.17.0.1",
                    "IPAddress": "172.17.0.2",
                    ...
```

Dans la même fiche, la partie `Config` liste les variables d'environnement :

```text
            "Env": [
                "MODE=demo",
                "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                "NGINX_VERSION=1.30.5",
                ...
            ],
```

Les variables s'affichent en clair : n'y mettez pas de mot de passe.

## 📁 4. Quels fichiers a-t-il modifiés ?

```bash
docker exec essai-web touch /tmp/essai.txt
docker diff essai-web
```

```text
C /etc
C /etc/nginx
...
A /run/nginx.pid
...
A /tmp/essai.txt
```

`A` signale un fichier ajouté, `C` un élément modifié par rapport à l'image.

## 📤 5. Sortir un fichier

```bash
docker cp essai-web:/etc/nginx/nginx.conf .
ls nginx.conf
```

```text
nginx.conf
```

Le fichier est copié dans votre répertoire courant, sans rien modifier dans le
conteneur.

## 🧹 Nettoyage

```bash
docker rm -f essai-web
rm nginx.conf
```

## 🎯 Le challenge

À vous : un conteneur inconnu tourne. Retrouvez ce qu'il a annoncé, comment on
l'atteint, et sortez un de ses fichiers, sans l'arrêter.

```bash
dsoxlab challenge docker-inspecter-un-conteneur
dsoxlab check docker-inspecter-un-conteneur
```
