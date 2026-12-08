# Reprendre la vitrine

Votre kubeconfig contient plusieurs contextes. La production, livrée par Helm,
a reçu une mise à jour cassée. La recette attend un nouveau message.

Travaillez dans `labs/vitrine-challenge-final/challenge/work/`. Le chart et ses
fichiers de values sont dans `vitrine/`.

1. Réglez `kubectl` sur le cluster `vitrine`, avec `prod` comme namespace par défaut.
2. Ramenez la production à une version saine.
3. Corrigez `vitrine/values-prod.yaml` pour qu'il concorde avec la release.
4. Mettez la recette à jour avec le message `Recette, version 2`.
5. Faites en sorte que vous seul puissiez lire `~/.kube/vitrine.yaml`.

Validez avec `dsoxlab check vitrine-challenge-final`. Il faut 70 sur 100, et les
points 2 et 5 sont obligatoires.

`dsoxlab clean vitrine-challenge-final` vous rend vos fichiers `~/.kube` d'avant.
