# Ship the storefront

Work in `labs/docker-challenge-vitrine/challenge/work/`.

**Ship.** Create a file `page/index.html` containing `La vitrine est ouverte`,
then start a container `etal`:

1. from `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb`;
2. serving your page on <http://localhost:8401>;
3. with the named volume `etal-donnees` mounted on `/donnees`.

**Repair.** The container `comptoir` stopped on an error.

4. Bring it back **without recreating it**.
5. In `reponses.txt`, line `cause=`, write what was missing.

Check with `dsoxlab check docker-challenge-vitrine`. You need 70 out of 100, and points 2 and 4 are mandatory.
