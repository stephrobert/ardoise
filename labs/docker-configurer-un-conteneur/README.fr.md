# Configurer un conteneur de l'extérieur

La même image doit servir une autre page et recevoir un autre réglage, sans être reconstruite.

Page associée : [documentation Docker](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/volumes/).

## 🔧 Avant de commencer

```bash
dsoxlab start docker-configurer-un-conteneur
```

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos identifiants et vos dates seront différents.

## 1. Donner une variable

`-e` donne une variable d'environnement au conteneur. `docker exec` lance une commande dedans, ici `printenv` qui affiche la variable.

```bash
docker run -d --name essai-env -e SALUT=bonjour nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker exec essai-env printenv SALUT
```

```text
bonjour
```

La fiche complète du conteneur la contient aussi, dans la partie `Config`, à la ligne `Env` :

```bash
docker inspect essai-env
```

```text
            "Env": [
                "SALUT=bonjour",
                "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                "NGINX_VERSION=1.30.5",
                ...
            ],
```

La variable se lit en clair : n'y mettez pas de mot de passe.

## 2. Changer la variable

```bash
docker run -d --name essai-env -e SALUT=bonsoir nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
docker: Error response from daemon: Conflict. The container name "/essai-env" is already in use ...
```

Une variable est fixée à la création. Pour la changer, supprimez le conteneur et recréez-le.

```bash
docker rm -f essai-env
docker run -d --name essai-env -e SALUT=bonsoir nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker exec essai-env printenv SALUT
```

```text
bonsoir
```

## 3. Servir un fichier de votre poste

Créez un dossier `essai`, puis avec `nano essai/index.html` écrivez `<h1>Version 1</h1>`.

```bash
mkdir essai
nano essai/index.html
```

`-v` monte votre dossier dans le conteneur. Le `./` indique un dossier d'ici, `:ro` interdit au conteneur d'y écrire.

```bash
docker run -d --name essai-page -p 8201:80 -v ./essai:/usr/share/nginx/html:ro nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
curl -s http://localhost:8201
```

```text
<h1>Version 1</h1>
```

Modifiez le fichier avec `nano` en `Version 2`, sans toucher au conteneur :

```bash
nano essai/index.html
curl -s http://localhost:8201
```

```text
<h1>Version 2</h1>
```

```bash
docker exec essai-page touch /usr/share/nginx/html/essai.txt
```

```text
touch: cannot touch '/usr/share/nginx/html/essai.txt': Read-only file system
```

Montez le **dossier**, pas le fichier seul. Mesuré avec un fichier monté seul : si un programme le remplace par un nouveau fichier au lieu d'écrire dedans, comme le font certains éditeurs, le conteneur continue de servir l'ancien contenu.

## 🧹 Nettoyage

```bash
docker rm -f essai-env essai-page
rm -r essai
```

## 🎯 Le challenge

Un serveur à configurer entièrement de l'extérieur.

```bash
dsoxlab challenge docker-configurer-un-conteneur
dsoxlab check docker-configurer-un-conteneur
```
