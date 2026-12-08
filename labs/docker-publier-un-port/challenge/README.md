# Three servers, three publications

Use the image `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb`.

1. Start `guichet`: it must answer on <http://localhost:8111>.
2. Start `reserve`: it must run without publishing any port.
3. `caisse` already exists and does not answer on <http://localhost:8112>. Fix it.
4. `caisse` must only be reachable from your own machine (`127.0.0.1`).

Check with `dsoxlab check docker-publier-un-port`.
