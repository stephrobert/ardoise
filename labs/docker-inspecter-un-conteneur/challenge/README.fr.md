# Retrouver les informations d'un conteneur

Le conteneur `greffier` tourne sur votre poste. Vous devez retrouver quatre
informations à son sujet. Ne l'arrêtez pas : arrêté, il n'a plus d'adresse ni
de port.

Travaillez dans `labs/docker-inspecter-un-conteneur/challenge/work/`.

| À trouver | Où l'écrire |
|---|---|
| Le jeton que `greffier` a affiché en démarrant | `reponses.txt`, ligne `jeton=` |
| L'adresse IP du conteneur | `reponses.txt`, ligne `adresse=` |
| Le port de votre poste qui mène au port 80 du conteneur | `reponses.txt`, ligne `port=` |
| Le fichier `/var/log/greffier/trace.log` du conteneur | à copier sous le nom `trace.log` |

Ces valeurs changent à chaque démarrage du lab.

Validez avec `dsoxlab check docker-inspecter-un-conteneur`.
