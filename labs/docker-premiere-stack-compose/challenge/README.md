# Your stack

Work in `labs/docker-premiere-stack-compose/challenge/work/`.

Write a `compose.yaml` whose first line is `name: lab-stack`, with two services:

- `web`, image `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb`, serving on <http://localhost:8611> a file `page/index.html` containing `Stack en service`;
- `client`, image `alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf`, kept alive by `sleep infinity`.

Start the stack. `client` must reach `http://web`.

Check with `dsoxlab check docker-premiere-stack-compose`.
