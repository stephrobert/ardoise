# Livrer la vitrine

Travaillez dans `labs/docker-challenge-vitrine/challenge/work/`.

**Livrer.** Créez un fichier `page/index.html` qui contient `La vitrine est ouverte`,
puis lancez un conteneur `etal` :

1. à partir de `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb` ;
2. qui sert votre page sur <http://localhost:8401> ;
3. avec le volume nommé `etal-donnees` monté sur `/donnees`.

**Réparer.** Le conteneur `comptoir` s'est arrêté sur une erreur.

4. Remettez-le en marche **sans le recréer**.
5. Dans `reponses.txt`, ligne `cause=`, écrivez ce qui manquait.

Validez avec `dsoxlab check docker-challenge-vitrine`. Il faut 70 sur 100, et les points 2 et 4 sont obligatoires.
