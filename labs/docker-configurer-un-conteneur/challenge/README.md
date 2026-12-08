# A server configured from outside

Work in `labs/docker-configurer-un-conteneur/challenge/work/`.

Create a folder `page` with a file `index.html` containing `Guichet ouvert`.

Start a container `affiche` from the image `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb`:

1. it serves your page on <http://localhost:8211>;
2. it has the variable `SERVICE=guichet`;
3. the page comes from your `page` folder, mounted on `/usr/share/nginx/html`;
4. the container cannot write into that folder.

Check with `dsoxlab check docker-configurer-un-conteneur`.
