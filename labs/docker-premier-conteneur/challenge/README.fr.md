# Trois conteneurs, trois états

Deux conteneurs existent déjà sur votre poste : `accueil`, qui tourne, et
`rebut`, qui est arrêté. L'image `lab-base:1.0` est là, rien à télécharger.

1. Lancez un conteneur `premier` à partir de `lab-base:1.0`. Il doit rester en marche.
2. Ses journaux doivent contenir la ligne `premier-est-la`.
3. Arrêtez `accueil` sans le supprimer.
4. Supprimez `rebut`.

Validez avec `dsoxlab check docker-premier-conteneur`.
