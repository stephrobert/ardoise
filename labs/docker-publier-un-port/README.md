# Publish a port

A server runs in a container and your browser cannot see it. You will make it reachable.

Related page: [Docker documentation](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/publier-un-port/).

## 🔧 Before you start

```bash
dsoxlab start docker-publier-un-port
```

Outputs come from Docker 29.9.2 on Debian 13, 8 December 2026. Your identifiers and dates will differ.

## 1. Without publishing

```bash
docker run -d --name essai-port nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker ps --filter name=essai-port
```

```text
CONTAINER ID   IMAGE          ...   STATUS         PORTS     NAMES
60eaf68c33a9   nginx:1.30.5   ...   Up 2 seconds   80/tcp    essai-port
```

The server listens on port 80 **of the container**. `curl` queries a web server from the terminal:

```bash
curl -sS http://localhost:8101
```

```text
curl: (7) Failed to connect to localhost port 8101 after 0 ms: Could not connect to server
```

## 2. With `-p`

`-p 8101:80` reads: port 8101 of your machine leads to port 80 of the container. The container must be recreated. `rm -f` removes it even while running.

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

`-I` asks for the headers only. Also open <http://localhost:8101> in your browser.

## 3. The wrong container port

```bash
docker run -d --name essai-faux -p 8102:8080 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker ps --filter name=essai-faux
curl -sS http://localhost:8102
```

```text
... Up 2 seconds   80/tcp, 0.0.0.0:8102->8080/tcp, ...   essai-faux
curl: (56) Recv failure: Connection reset by peer
```

The container is `Up` yet nothing answers: nobody listens on its port 8080. The `PORTS` column shows the mistake.

## 4. A host port can only be used once

```bash
docker run -d --name essai-double -p 8101:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
docker: Error response from daemon: ... Bind for 0.0.0.0:8101 failed: port is already allocated
```

The container was created anyway, in state `Created`: remove it before trying again.

## 5. Keep access on your machine only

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

`0.0.0.0` accepts connections from other machines. `127.0.0.1` only accepts those from your own: the careful choice.

## 🧹 Cleanup

```bash
docker rm -f essai-port essai-faux essai-double essai-local
```

## 🎯 The challenge

Three servers to make reachable, or not.

```bash
dsoxlab challenge docker-publier-un-port
dsoxlab check docker-publier-un-port
```
