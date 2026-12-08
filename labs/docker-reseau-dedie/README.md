# Talk to each other by name

One container must reach another. Which address? Its name, provided they are on the right network.

Related page: [Docker documentation](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/network/).

## 🔧 Before you start

```bash
dsoxlab start docker-reseau-dedie
```

Outputs come from Docker 29.9.2 on Debian 13, 8 December 2026. Your identifiers and dates will differ.

## 1. On the default network

Start a web server and a client. `wget` fetches a page, `-qO-` prints it.

```bash
docker run -d --name essai-web nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker run -d --name essai-client alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-client wget -qO- http://essai-web
```

```text
wget: bad address 'essai-web'
```

The client does not know who `essai-web` is: the default network does not resolve container names.

## 2. Create your own network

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

On a network you create, a container is reached by its name. No port was published: the two containers talk to each other.

To start a container straight on a network, add `--network <network>` to `docker run`.

## 3. Remove the network

```bash
docker network rm essai-reseau
```

```text
Error response from daemon: error while removing network: network essai-reseau has active endpoints (...)
```

Remove the containers plugged into it first.

## 🧹 Cleanup

```bash
docker rm -f essai-web essai-client
docker network rm essai-reseau
```

## 🎯 The challenge

Plug containers so that they find each other by name.

```bash
dsoxlab challenge docker-reseau-dedie
dsoxlab check docker-reseau-dedie
```
