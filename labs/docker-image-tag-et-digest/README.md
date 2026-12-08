# Tag, digest and latest

Two containers started under the same image name can run two different versions.

Related page: [Docker documentation](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epingler-et-livrer-hors-ligne/).

## 🔧 Before you start

```bash
dsoxlab start docker-image-tag-et-digest
```

Outputs come from Docker 29.9.2 on Debian 13, 8 December 2026. Your identifiers and dates will differ.

## 1. Read the digest of an image

The tag (`1.29.8`) is a label. The digest is a fingerprint computed from the content.

```bash
docker pull nginx:1.29.8
docker images --digests nginx
```

```text
REPOSITORY   TAG       DIGEST            IMAGE ID       ...
nginx        1.29.8    sha256:1881968aff6f...   1881968aff6f   ...
```

To name exactly that content, write the tag, then `@` and the digest:

```bash
docker run -d --name essai-digest nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea
```

## 2. Move a tag

`docker tag` puts one more name on an image. Put `essai-web:prod` on 1.29.8 and start a container:

Here the image is named by its tag alone on purpose: this is how you see a tag move to another content.

```bash
docker tag nginx:1.29.8 essai-web:prod
docker run -d --name essai-ancien -p 8301:80 essai-web:prod
```

Then move the same name to 1.30.5 and start a second container:

```bash
docker pull nginx:1.30.5
docker tag nginx:1.30.5 essai-web:prod
docker run -d --name essai-neuf -p 8302:80 essai-web:prod
```

```bash
curl -sI http://localhost:8301
curl -sI http://localhost:8302
```

```text
HTTP/1.1 200 OK
Server: nginx/1.29.8
...
HTTP/1.1 200 OK
Server: nginx/1.30.5
...
```

Same name, two versions. The first container did not change: an image is not swapped under an existing container.

```bash
docker ps --filter name=essai-
```

```text
CONTAINER ID   IMAGE            ...   NAMES
2f4c1bb77296   essai-web:prod   ...   essai-neuf
7afc73e46687   1881968aff6f     ...   essai-ancien
6107513e121b   nginx:1.29.8     ...   essai-digest
```

For the old container Docker no longer shows the name, which now means something else, but the identifier of its image.

```bash
docker rmi essai-web:prod
```

```text
Untagged: essai-web:prod
```

Only the name is removed: the image stays, as `nginx:1.30.5`.

## 3. What `latest` hides

**Counter-example, do not do this in production.** `latest` is a tag like any other, which the publisher moves. Its name states no version: you must ask the image. `--rm` removes the container as soon as it is done.

```bash
docker run --rm nginx:latest nginx -v
```

```text
...
nginx version: nginx/1.31.10
```

## 🧹 Cleanup

```bash
docker rm -f essai-digest essai-ancien essai-neuf
docker rmi nginx:latest
```

## 🎯 The challenge

Name an image without ambiguity, and find a version left behind.

```bash
dsoxlab challenge docker-image-tag-et-digest
dsoxlab check docker-image-tag-et-digest
```
