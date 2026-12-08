# Quelle version tourne ?

Travaillez dans `labs/docker-image-tag-et-digest/challenge/work/`.

Deux conteneurs, `rose` et `lune`, ont été lancés sous le nom `lab-web:prod`.
Ils n'exécutent pas la même version.

1. Lancez un conteneur `fige` désigné par `nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea`.
2. Posez le tag `lab-web:stable` sur l'image `nginx:1.30.5`.
3. Dans `reponses.txt`, ligne `ancien=`, écrivez le nom du conteneur resté sur l'ancienne version.
4. Ligne `version=`, écrivez cette version.

Les ports publiés vous aideront à interroger `rose` et `lune`.

Validez avec `dsoxlab check docker-image-tag-et-digest`.
