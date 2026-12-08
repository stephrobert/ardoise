# Configure a container from outside

The same image must serve another page and receive another setting, without being rebuilt.

Related page: [Docker documentation](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/volumes/).

## 🔧 Before you start

```bash
dsoxlab start docker-configurer-un-conteneur
```

Outputs come from Docker 29.9.2 on Debian 13, 8 December 2026. Your identifiers and dates will differ.

## 1. Pass a variable

`-e` gives the container an environment variable. `docker exec` runs a command inside it, here `printenv` which shows the variable.

```bash
docker run -d --name essai-env -e SALUT=bonjour nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker exec essai-env printenv SALUT
```

```text
bonjour
```

The full record of the container holds it too, in the `Config` part, on the `Env` line:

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

The variable is readable in clear text: do not put a password in it.

## 2. Change the variable

```bash
docker run -d --name essai-env -e SALUT=bonsoir nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
docker: Error response from daemon: Conflict. The container name "/essai-env" is already in use ...
```

A variable is set at creation. To change it, remove the container and create it again.

```bash
docker rm -f essai-env
docker run -d --name essai-env -e SALUT=bonsoir nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker exec essai-env printenv SALUT
```

```text
bonsoir
```

## 3. Serve a file from your machine

Create a folder `essai`, then with `nano essai/index.html` write `<h1>Version 1</h1>`.

```bash
mkdir essai
nano essai/index.html
```

`-v` mounts your folder inside the container. `./` means a folder here, `:ro` forbids the container to write in it.

```bash
docker run -d --name essai-page -p 8201:80 -v ./essai:/usr/share/nginx/html:ro nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
curl -s http://localhost:8201
```

```text
<h1>Version 1</h1>
```

Change the file with `nano` to `Version 2`, without touching the container:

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

Mount the **folder**, not the single file. Measured with a single mounted file: if a program replaces it with a new file instead of writing into it, as some editors do, the container keeps serving the old content.

## 🧹 Cleanup

```bash
docker rm -f essai-env essai-page
rm -r essai
```

## 🎯 The challenge

A server to configure entirely from outside.

```bash
dsoxlab challenge docker-configurer-un-conteneur
dsoxlab check docker-configurer-un-conteneur
```
