# Publier un port

Un serveur tourne dans un conteneur, et votre navigateur ne le voit pas. Vous allez le rendre joignable.

Page associée : [documentation Docker](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/publier-un-port/).

## 🔧 Avant de commencer

```bash
dsoxlab start docker-publier-un-port
```

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos identifiants et vos dates seront différents.

## 1. Sans publication

```bash
docker run -d --name essai-port nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker ps --filter name=essai-port
```

```text
CONTAINER ID   IMAGE          ...   STATUS         PORTS     NAMES
60eaf68c33a9   nginx:1.30.5   ...   Up 2 seconds   80/tcp    essai-port
```

Le serveur attend sur le port 80 **du conteneur**. `curl` interroge un serveur web depuis le terminal :

```bash
curl -sS http://localhost:8101
```

```text
curl: (7) Failed to connect to localhost port 8101 after 0 ms: Could not connect to server
```

## 2. Avec `-p`

`-p 8101:80` se lit : le port 8101 de votre poste mène au port 80 du conteneur. Il faut recréer le conteneur. `rm -f` le supprime même en marche.

```bash
docker rm -f essai-port
docker run -d --name essai-port -p 8101:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
curl -sI http://localhost:8101
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
...
```

`-I` demande seulement les en-têtes. Ouvrez aussi <http://localhost:8101> dans votre navigateur.

## 3. Le mauvais port du conteneur

```bash
docker run -d --name essai-faux -p 8102:8080 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker ps --filter name=essai-faux
curl -sS http://localhost:8102
```

```text
... Up 2 seconds   80/tcp, 0.0.0.0:8102->8080/tcp, ...   essai-faux
curl: (56) Recv failure: Connection reset by peer
```

Le conteneur est `Up` et pourtant rien ne répond : personne n'écoute sur son port 8080. La colonne `PORTS` montre l'erreur.

## 4. Un port du poste ne sert qu'une fois

```bash
docker run -d --name essai-double -p 8101:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
docker: Error response from daemon: ... Bind for 0.0.0.0:8101 failed: port is already allocated
```

Le conteneur a tout de même été créé, à l'état `Created` : supprimez-le avant de recommencer.

## 5. Réserver l'accès à votre poste

```bash
docker run -d --name essai-local -p 127.0.0.1:8103:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-local
docker port essai-port
```

```text
80/tcp -> 127.0.0.1:8103
80/tcp -> 0.0.0.0:8101
80/tcp -> [::]:8101
```

`0.0.0.0` accepte les connexions venues d'autres machines. `127.0.0.1` n'accepte que celles de votre poste : c'est le choix prudent.

## 🧹 Nettoyage

```bash
docker rm -f essai-port essai-faux essai-double essai-local
```

## 🎯 Le challenge

Trois serveurs à rendre joignables, ou non.

```bash
dsoxlab challenge docker-publier-un-port
dsoxlab check docker-publier-un-port
```
