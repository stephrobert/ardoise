# Se parler par son nom

Les conteneurs `annuaire` (un serveur web) et `visiteur` tournent déjà.
`visiteur` ne trouve pas `annuaire` par son nom.

1. Créez un réseau `lab-reseau`.
2. Branchez-y `annuaire` sans le recréer.
3. `visiteur` doit joindre `http://annuaire`.
4. Lancez un conteneur `neuf`, à partir de `alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf`, directement sur `lab-reseau`.
   `sleep infinity` le garde en vie.

Validez avec `dsoxlab check docker-reseau-dedie`.
