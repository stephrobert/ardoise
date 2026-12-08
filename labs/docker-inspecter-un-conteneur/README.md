# Question a running container

A container is running and you want to know what it does. You ask Docker, without
stopping it. You will question a web server, one question at a time.

Related page (French): [Inspect a running container](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/inspecter-un-conteneur/).

## 🔧 Before you start

```bash
dsoxlab start docker-inspecter-un-conteneur
```

Everything happens on your workstation, with your own Docker. The `greffier` container belongs to the challenge: leave it alone during the course.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## ▶️ Start a practice server

```bash
docker run -d --name essai-web -e MODE=demo -p 8099:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

`-e` sets an environment variable. `-p 8099:80` links port 8099 of the machine to
port 80 of the container.

```bash
curl -I http://localhost:8099
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
...
```

## 📜 1. What did it print?

```bash
docker logs essai-web
```

You see it starting, then every visit. For the last line only:

```bash
docker logs --tail 1 essai-web
```

```text
172.17.0.1 - - [08/Dec/2026:19:52:01 +0000] "HEAD / HTTP/1.1" 200 0 "-" "curl/8.14.1" "-"
```

## 🚪 2. Which port does it answer on?

```bash
docker port essai-web
```

```text
80/tcp -> 0.0.0.0:8099
80/tcp -> [::]:8099
```

Left: the container port. Right: the machine address and port, IPv4 then IPv6.

## 🌐 3. What is its address?

`docker inspect` prints the whole record of the container:

```bash
docker inspect essai-web
```

The record is long. Scroll up to the `NetworkSettings` part, near the end. The
address is on the `IPAddress` line of the `bridge` network, the default one:

```text
            "Networks": {
                "bridge": {
                    ...
                    "Gateway": "172.17.0.1",
                    "IPAddress": "172.17.0.2",
                    ...
```

In the same record, the `Config` part lists the environment variables:

```text
            "Env": [
                "MODE=demo",
                "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                "NGINX_VERSION=1.30.5",
                ...
            ],
```

Variables are shown in clear text: do not put a password there.

## 📁 4. Which files did it change?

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

`A` means added, `C` means changed compared with the image.

## 📤 5. Copy a file out

```bash
docker cp essai-web:/etc/nginx/nginx.conf .
ls nginx.conf
```

```text
nginx.conf
```

The file is copied into your current directory, without changing the container.

## 🧹 Cleanup

```bash
docker rm -f essai-web
rm nginx.conf
```

## 🎯 The challenge

Your turn: an unknown container is running. Find what it announced and how to reach
it, and copy one of its files out, without stopping it.

```bash
dsoxlab challenge docker-inspecter-un-conteneur
dsoxlab check docker-inspecter-un-conteneur
```
