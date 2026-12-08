# Livrer une image

Travaillez dans `labs/docker-construire-une-image/challenge/work/`.

1. Écrivez un `Dockerfile` et un `index.html` qui contient `Livraison prete`, puis construisez l'image `lab-livre:1.0`.
2. Le Dockerfile part de `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb`.
3. Lancez un conteneur `livre` qui sert la page sur <http://localhost:8511>.
4. La page est dans l'image : aucun dossier monté.

Validez avec `dsoxlab check docker-construire-une-image`.
