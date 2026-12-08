# Une première stack Compose

Lancer deux conteneurs à la main demande deux longues commandes à retenir. Un fichier les remplace.

Page associée : [documentation Docker](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/).

## 🔧 Avant de commencer

```bash
dsoxlab start docker-premiere-stack-compose
```

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos identifiants et vos dates seront différents.

Compose décrit plusieurs conteneurs dans un fichier, `compose.yaml`, et les gère ensemble. Sorties relevées avec Docker Compose 5.6.1.

## 1. Écrire le fichier

```bash
mkdir -p essai/page
cd essai
```

Avec `nano page/index.html`, écrivez `<h1>Bonjour Compose</h1>`. Avec `nano compose.yaml`, écrivez ceci, en respectant les espaces :

```text
services:
  web:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    ports:
      - "127.0.0.1:8601:80"
    volumes:
      - ./page:/usr/share/nginx/html:ro
  client:
    image: alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
    command: sleep infinity
```

Chaque entrée de `services` est un conteneur. `ports` et `volumes` correspondent aux options `-p` et `-v`.

## 2. Démarrer

```bash
docker compose up -d
docker compose ps
curl -s http://localhost:8601
```

```text
...
NAME             ...   SERVICE   ...   STATUS         PORTS
essai-client-1   ...   client    ...   Up 2 seconds
essai-web-1      ...   web       ...   Up 2 seconds   127.0.0.1:8601->80/tcp
<h1>Bonjour Compose</h1>
```

## 3. Se parler par le nom du service

```bash
docker compose exec client wget -qO- http://web
```

```text
<h1>Bonjour Compose</h1>
```

Compose a créé un réseau pour vous : chaque service se joint par son nom.

## 4. Lire les journaux, puis tout arrêter

```bash
docker compose logs web
docker compose down
```

`down` supprime les conteneurs et le réseau de la stack. Votre fichier et votre dossier `page` restent.

## 🧹 Nettoyage

```bash
cd ..
rm -r essai
```

## 🎯 Le challenge

Écrire et démarrer votre propre stack.

```bash
dsoxlab challenge docker-premiere-stack-compose
dsoxlab check docker-premiere-stack-compose
```
