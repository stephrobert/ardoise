# Construire sa propre image

Jusqu'ici la page venait d'un fichier de votre poste. Pour la livrer ailleurs, elle doit être dans l'image.

Page associée : [documentation Docker](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/ecrire-dockerfile/).

## 🔧 Avant de commencer

```bash
dsoxlab start docker-construire-une-image
```

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos identifiants et vos dates seront différents.

## 1. Écrire la recette

Créez un dossier `essai` et placez-vous dedans :

```bash
mkdir essai
cd essai
```

Avec `nano index.html`, écrivez `<h1>Version 1.0</h1>`. Avec `nano Dockerfile`, écrivez ces trois lignes :

```text
FROM nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
COPY index.html /usr/share/nginx/html/index.html
RUN date > /usr/share/nginx/html/construit.txt
```

`FROM` donne l'image de départ, `COPY` ajoute un fichier, `RUN` exécute une commande **pendant la construction**. La commande de démarrage est héritée de nginx.

## 2. Construire

`-t` donne un nom et une version. Le point final désigne le dossier envoyé à Docker.

```bash
docker build -t essai-image:1.0 .
docker images essai-image
docker history essai-image:1.0
```

```text
essai-image:1.0   ea6055c2b36a   240MB ...
...
RUN /bin/sh -c date > /usr/share/nginx/html/…    24.6kB
COPY index.html /usr/share/nginx/html/index.…    24.6kB
CMD ["nginx" "-g" "daemon off;"]               0B
...
```

Chaque ligne de `history` est une couche. Les deux du haut sont les vôtres.

## 3. Lancer

```bash
docker run -d --name essai-un -p 8501:80 essai-image:1.0
curl -s http://localhost:8501
curl -s http://localhost:8501/construit.txt
```

```text
<h1>Version 1.0</h1>
Tue Dec  8 21:12:50 UTC 2026
```

La date est celle de la construction, pas celle du démarrage.

## 4. Livrer une nouvelle version

Changez la page en `Version 1.1` avec `nano`, puis :

```bash
docker build -t essai-image:1.1 .
docker run -d --name essai-deux -p 8502:80 essai-image:1.1
curl -s http://localhost:8501
curl -s http://localhost:8502
```

```text
<h1>Version 1.0</h1>
<h1>Version 1.1</h1>
```

Le premier conteneur garde son image : modifier un fichier du poste ne change ni l'image déjà construite ni le conteneur.

## 🧹 Nettoyage

```bash
docker rm -f essai-un essai-deux
docker rmi essai-image:1.0 essai-image:1.1
cd ..
rm -r essai
```

## 🎯 Le challenge

Construire une image qui contient sa page.

```bash
dsoxlab challenge docker-construire-une-image
dsoxlab check docker-construire-une-image
```
