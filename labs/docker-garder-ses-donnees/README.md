# Keep the data of a container

You remove a container and create it again. What is left of what it had written?

Related page: [Docker documentation](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/volumes/).

## 🔧 Before you start

```bash
dsoxlab start docker-garder-ses-donnees
```

Outputs come from Docker 29.9.2 on Debian 13, 8 December 2026. Your identifiers and dates will differ.

## 1. Removing loses the files

`touch` creates an empty file, `ls` lists a folder.

```bash
docker run -d --name essai-note alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-note touch /srv/note.txt
docker exec essai-note ls /srv
```

```text
note.txt
```

Remove the container, create it again from the same image, and look:

```bash
docker rm -f essai-note
docker run -d --name essai-note alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-note ls /srv
```

Nothing is shown: the file left with the old container.

## 2. Store the files in a volume

A volume is a space managed by Docker, outside the container. `-v essai-donnees:/srv` mounts the volume `essai-donnees` on `/srv`, creating it if needed.

```bash
docker rm -f essai-note
docker run -d --name essai-note -v essai-donnees:/srv alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-note touch /srv/note.txt
docker rm -f essai-note
docker volume ls
```

```text
DRIVER    VOLUME NAME
...
local     essai-donnees
```

The volume outlives the container. Other volumes may appear in the list. Create the container again:

```bash
docker run -d --name essai-note -v essai-donnees:/srv alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf sleep 600
docker exec essai-note ls /srv
```

```text
note.txt
```

## 3. Remove a volume

```bash
docker volume rm essai-donnees
```

```text
Error response from daemon: remove essai-donnees: volume is in use - [f217dde6ac91...]
```

A volume in use cannot be removed. Remove the container first. After `volume rm`, the files are gone for good.

## 🧹 Cleanup

```bash
docker rm -f essai-note
docker volume rm essai-donnees
```

## 🎯 The challenge

Find data again, and remove a container without losing its data.

```bash
dsoxlab challenge docker-garder-ses-donnees
dsoxlab check docker-garder-ses-donnees
```
