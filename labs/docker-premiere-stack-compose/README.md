# A first Compose stack

Starting two containers by hand means two long commands to remember. One file replaces them.

Related page: [Docker documentation](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cli/).

## 🔧 Before you start

```bash
dsoxlab start docker-premiere-stack-compose
```

Outputs come from Docker 29.9.2 on Debian 13, 8 December 2026. Your identifiers and dates will differ.

Compose describes several containers in one file, `compose.yaml`, and manages them together. Outputs taken with Docker Compose 5.6.1.

## 1. Write the file

```bash
mkdir -p essai/page
cd essai
```

With `nano page/index.html`, write `<h1>Bonjour Compose</h1>`. With `nano compose.yaml`, write this, keeping the spaces:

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

Each entry under `services` is a container. `ports` and `volumes` match the `-p` and `-v` options.

## 2. Start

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

## 3. Talk using the service name

```bash
docker compose exec client wget -qO- http://web
```

```text
<h1>Bonjour Compose</h1>
```

Compose created a network for you: each service is reached by its name.

## 4. Read the logs, then stop everything

```bash
docker compose logs web
docker compose down
```

`down` removes the containers and network of the stack. Your file and `page` folder stay.

## 🧹 Cleanup

```bash
cd ..
rm -r essai
```

## 🎯 The challenge

Write and start your own stack.

```bash
dsoxlab challenge docker-premiere-stack-compose
dsoxlab check docker-premiere-stack-compose
```
