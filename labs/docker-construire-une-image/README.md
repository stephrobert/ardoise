# Build your own image

So far the page came from a file on your machine. To ship it elsewhere, it must be inside the image.

Related page: [Docker documentation](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/ecrire-dockerfile/).

## 🔧 Before you start

```bash
dsoxlab start docker-construire-une-image
```

Outputs come from Docker 29.9.2 on Debian 13, 8 December 2026. Your identifiers and dates will differ.

## 1. Write the recipe

Create a folder `essai` and go into it:

```bash
mkdir essai
cd essai
```

With `nano index.html`, write `<h1>Version 1.0</h1>`. With `nano Dockerfile`, write these three lines:

```text
FROM nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
COPY index.html /usr/share/nginx/html/index.html
RUN date > /usr/share/nginx/html/construit.txt
```

`FROM` gives the starting image, `COPY` adds a file, `RUN` runs a command **while building**. The start command is inherited from nginx.

## 2. Build

`-t` gives a name and a version. The final dot is the folder sent to Docker.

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

Each line of `history` is a layer. The top two are yours.

## 3. Run

```bash
docker run -d --name essai-un -p 8501:80 essai-image:1.0
curl -s http://localhost:8501
curl -s http://localhost:8501/construit.txt
```

```text
<h1>Version 1.0</h1>
Tue Dec  8 21:12:50 UTC 2026
```

The date is the build date, not the start date.

## 4. Ship a new version

Change the page to `Version 1.1` with `nano`, then:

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

The first container keeps its image: editing a file on your machine changes neither the built image nor the container.

## 🧹 Cleanup

```bash
docker rm -f essai-un essai-deux
docker rmi essai-image:1.0 essai-image:1.1
cd ..
rm -r essai
```

## 🎯 The challenge

Build an image that contains its page.

```bash
dsoxlab challenge docker-construire-une-image
dsoxlab check docker-construire-une-image
```
