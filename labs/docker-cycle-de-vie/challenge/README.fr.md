# Redémarrer sans recréer

Deux conteneurs existent déjà : `dormeur`, arrêté, qui contient le fichier
`/empreinte.txt`, et `actif`, qui tourne. L'image `lab-cycle:1.0` est là.

Travaillez dans `labs/docker-cycle-de-vie/challenge/work/`.

1. Remettez `dormeur` en marche. Ce doit être le même conteneur : son
   identifiant d'origine est noté dans `id-dormeur.txt`.
2. Son fichier `/empreinte.txt` doit toujours être là.
3. Mettez `actif` en pause.
4. Créez à partir de `lab-cycle:1.0` un conteneur `sortie` qui se termine avec le code `42`.

Validez avec `dsoxlab check docker-cycle-de-vie`.
