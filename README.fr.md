# ardoise

**Langue :** [English](./README.md) · [Français](./README.fr.md)

[![CI](https://github.com/stephrobert/ardoise/actions/workflows/ci.yml/badge.svg)](https://github.com/stephrobert/ardoise/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/stephrobert/ardoise?label=OpenSSF%20Scorecard)](https://securityscorecards.dev/viewer/?uri=github.com/stephrobert/ardoise)
[![Conformité Plumber](https://score.getplumber.io/github.com/stephrobert/ardoise.svg)](https://score.getplumber.io/github.com/stephrobert/ardoise)
[![SLSA 3](https://slsa.dev/images/gh-badge-level3.svg)](https://slsa.dev)
[![Licence : CC BY 4.0](https://img.shields.io/badge/Licence-CC%20BY%204.0-lightgrey.svg)](./LICENSE)

Des labs pour passer de Docker à Kubernetes sur son propre poste, destinés aux
administrateurs système et aux développeurs qui débutent avec les conteneurs.

## Ce que vous saurez faire

Lancer et dépanner un conteneur, publier un port, désigner une image par son
digest, puis déployer la même application sur Kubernetes, la mettre à jour,
revenir en arrière et la livrer avec Helm.

Les sections se suivent dans l'ordre : Docker, puis « la vitrine » sur
Kubernetes, puis des labs Kubernetes complémentaires.

## Prérequis

- Ubuntu, sous WSL2 sur un poste Windows
- Docker Engine, utilisable sans `sudo`
- kind, kubectl et Helm 4
- `git`, [`uv`](https://docs.astral.sh/uv/) et `dsoxlab`

Les labs ont été joués sur Debian 13 avec Docker 29.9.2, kind 0.33.0,
kubectl 1.37.3, Helm 4.3.3 et dsoxlab 0.11.7. Ils n'ont pas encore été joués
sous WSL2.

Pour kind sous Linux, augmentez cette limite avant le premier cluster :

```bash
echo 'fs.inotify.max_user_instances=512' | sudo tee /etc/sysctl.d/99-kind.conf
sudo sysctl --system
```

Mémoire mesurée sur une machine de 10 Go : 1,6 Go utilisés avec le cluster
`vitrine` seul, 2,9 Go avec trois clusters.

Aucune machine virtuelle n'est à créer : `dsoxlab provision` ne sert pas ici.

## Installation

```bash
uv tool install dsoxlab
git clone https://github.com/stephrobert/ardoise.git
cd ardoise
dsoxlab doctor
```

## Télécharger les images d'avance

À lancer une fois, Docker démarré, avec une bonne connexion :

```bash
python3 scripts/precharger-les-images.py
```

Le script lit dans les labs les images à télécharger, dont celle des nœuds kind.
Il peut être relancé. Les nœuds du cluster Kubernetes téléchargent ensuite
eux-mêmes les images de leurs Pods.

## Jouer un lab

Lancez les commandes depuis le dossier du catalogue.

```bash
dsoxlab list-labs               # les labs, dans l'ordre
dsoxlab start <lab>             # préparer le lab et ouvrir son terminal
dsoxlab course <lab>            # lire le cours
dsoxlab challenge <lab>         # lire la mission
dsoxlab hint <lab>              # demander un indice
dsoxlab check <lab>             # vérifier
dsoxlab clean <lab>             # retirer ce que le lab a créé
```

Les labs Kubernetes `vitrine-*` partagent un cluster kind nommé `vitrine`, qui
reste en place d'un lab à l'autre.

## Catalogue

### Docker sur le poste

| Lab | Sujet |
|---|---|
| `docker-premier-conteneur` | Lancer, arrêter, supprimer : trois verbes qui ne se recouvrent pas |
| `docker-cycle-de-vie` | Le cycle de vie : redémarrer n'est pas recréer |
| `docker-garder-ses-donnees` | Garder les données d'un conteneur |
| `docker-publier-un-port` | Publier un port |
| `docker-inspecter-un-conteneur` | Interroger un conteneur en marche |
| `docker-configurer-un-conteneur` | Configurer un conteneur de l'extérieur |
| `docker-image-tag-et-digest` | Tag, digest et latest |
| `docker-construire-une-image` | Construire sa propre image |
| `docker-challenge-vitrine` | Livrer la vitrine sur le poste : challenge |
| `docker-reseau-dedie` | Se parler par son nom |
| `docker-premiere-stack-compose` | Une première stack Compose |

### La vitrine, du Pod à Helm

| Lab | Sujet |
|---|---|
| `vitrine-premier-contact` | Faire connaissance avec le cluster vitrine |
| `vitrine-pod-seul` | Un Pod seul ne revient pas |
| `vitrine-deployment` | Décrire trois Pods et laisser Kubernetes les tenir |
| `vitrine-service-et-port-forward` | Joindre la vitrine par un Service |
| `vitrine-configmap-et-secret` | Sortir le message de l'image |
| `vitrine-probes` | Dire à Kubernetes quand la vitrine sait répondre |
| `vitrine-rolling-update-et-retour` | Livrer une version, la casser, revenir |
| `vitrine-helm-chart-et-rendu` | Compléter le chart et afficher le rendu |
| `vitrine-helm-release-par-environnement` | Un chart, deux releases |
| `vitrine-helm-upgrade-et-rollback` | Mettre à jour, revenir, puis corriger le fichier |
| `vitrine-challenge-final` | Reprendre la vitrine : challenge final |

### Kubernetes sur kind

| Lab | Sujet |
|---|---|
| `k8s-creer-un-cluster-kind` | Créer un cluster kind multi-nœuds |
| `k8s-premier-deploiement` | Déployer, exposer et mettre à l'échelle une première application |
| `k8s-changer-de-contexte` | Changer de contexte et fixer le namespace par défaut |
| `k8s-observer-la-reconciliation` | Observer la réconciliation du control plane |
| `cka-deployment-rollout-rollback` | Revenir en arrière sur un déploiement bloqué, puis livrer la bonne version |
| `k8s-challenge-premier-deploiement` | Livrer la vitrine et remettre le stock en marche |

## Contribuer

Lis [`CONTRIBUTING.fr.md`](./CONTRIBUTING.fr.md). En bref : un lab est prouvé
**dans les deux sens** avant d'être fusionné, `dsoxlab validate-structure` est
vert, et l'énoncé existe en anglais et en français.

Tout ce qui s'affiche est bilingue. Un document traduit d'un seul côté est
signalé par le validateur, et non laissé à la bonne volonté.

## Licence

Voir [`LICENSE`](./LICENSE).
