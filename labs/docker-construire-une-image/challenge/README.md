# Ship an image

Work in `labs/docker-construire-une-image/challenge/work/`.

1. Write a `Dockerfile` and an `index.html` containing `Livraison prete`, then build the image `lab-livre:1.0`.
2. The Dockerfile starts from `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb`.
3. Start a container `livre` serving the page on <http://localhost:8511>.
4. The page is inside the image: no mounted folder.

Check with `dsoxlab check docker-construire-une-image`.
