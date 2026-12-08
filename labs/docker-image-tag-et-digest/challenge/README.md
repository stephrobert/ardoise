# Which version is running?

Work in `labs/docker-image-tag-et-digest/challenge/work/`.

Two containers, `rose` and `lune`, were started under the name `lab-web:prod`.
They do not run the same version.

1. Start a container `fige` named by `nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea`.
2. Put the tag `lab-web:stable` on the image `nginx:1.30.5`.
3. In `reponses.txt`, line `ancien=`, write the name of the container left on the old version.
4. Line `version=`, write that version.

The published ports will help you query `rose` and `lune`.

Check with `dsoxlab check docker-image-tag-et-digest`.
