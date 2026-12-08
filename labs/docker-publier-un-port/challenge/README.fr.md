# Trois serveurs, trois publications

Utilisez l'image `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb`.

1. Lancez `guichet` : il doit répondre sur <http://localhost:8111>.
2. Lancez `reserve` : il doit tourner sans publier aucun port.
3. `caisse` existe déjà et ne répond pas sur <http://localhost:8112>. Réparez-le.
4. `caisse` ne doit être joignable que depuis votre poste (`127.0.0.1`).

Validez avec `dsoxlab check docker-publier-un-port`.
