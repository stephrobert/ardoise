# Retrouver ses données

Utilisez l'image `alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf`.

Le conteneur `registre` a été supprimé. Ses données sont dans le volume `lab-registre`.

1. Recréez un conteneur `registre`, en marche, avec ce volume monté sur `/donnees`.
   `sleep infinity` le garde en vie.
2. Il doit retrouver le fichier `/donnees/clients.txt` d'origine.
3. Supprimez le conteneur `brouillon`.
4. Gardez son volume `lab-brouillon`.

Validez avec `dsoxlab check docker-garder-ses-donnees`.
