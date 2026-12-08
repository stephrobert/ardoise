# Votre stack

Travaillez dans `labs/docker-premiere-stack-compose/challenge/work/`.

Écrivez un `compose.yaml` dont la première ligne est `name: lab-stack`, avec deux services :

- `web`, image `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb`, qui sert sur <http://localhost:8611> un fichier `page/index.html` contenant `Stack en service` ;
- `client`, image `alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf`, gardé en vie par `sleep infinity`.

Démarrez la stack. `client` doit joindre `http://web`.

Validez avec `dsoxlab check docker-premiere-stack-compose`.
