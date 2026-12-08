# ardoise

**Language:** [English](./README.md) · [Français](./README.fr.md)

[![CI](https://github.com/stephrobert/ardoise/actions/workflows/ci.yml/badge.svg)](https://github.com/stephrobert/ardoise/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/stephrobert/ardoise?label=OpenSSF%20Scorecard)](https://securityscorecards.dev/viewer/?uri=github.com/stephrobert/ardoise)
[![Plumber compliance](https://score.getplumber.io/github.com/stephrobert/ardoise.svg)](https://score.getplumber.io/github.com/stephrobert/ardoise)
[![SLSA 3](https://slsa.dev/images/gh-badge-level3.svg)](https://slsa.dev)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](./LICENSE)

Labs to go from Docker to Kubernetes on your own machine, for system
administrators and developers who are new to containers.

## What you will be able to do

Run and troubleshoot a container, publish a port, name an image by its digest,
then deploy the same application on Kubernetes, update it, roll it back and
ship it with Helm.

Sections follow each other: Docker, then "the vitrine" on Kubernetes, then
additional Kubernetes labs.

## Requirements

- Ubuntu, under WSL2 on a Windows machine
- Docker Engine, usable without `sudo`
- kind, kubectl and Helm 4
- `git`, [`uv`](https://docs.astral.sh/uv/) and `dsoxlab`

The labs were played on Debian 13 with Docker 29.9.2, kind 0.33.0,
kubectl 1.37.3, Helm 4.3.3 and dsoxlab 0.11.7. They have not been played under
WSL2 yet.

For kind on Linux, raise this limit before the first cluster:

```bash
echo 'fs.inotify.max_user_instances=512' | sudo tee /etc/sysctl.d/99-kind.conf
sudo sysctl --system
```

Memory measured on a 10 GB machine: 1.6 GB used with the `vitrine` cluster
alone, 2.9 GB with three clusters.

No virtual machine to create: `dsoxlab provision` is not used here.

## Install

```bash
uv tool install dsoxlab
git clone https://github.com/stephrobert/ardoise.git
cd ardoise
dsoxlab doctor
```

## Download the images in advance

Run it once, with Docker started and a good connection:

```bash
python3 scripts/precharger-les-images.py
```

The script reads from the labs the images to download, including the kind node
image. You can run it again. The nodes of the Kubernetes cluster later download
the images of their Pods themselves. Its messages are in French.

## Play a lab

Run the commands from the catalog folder.

```bash
dsoxlab list-labs               # the labs, in order
dsoxlab start <lab>             # prepare the lab and open its terminal
dsoxlab course <lab>            # read the course
dsoxlab challenge <lab>         # read the mission
dsoxlab hint <lab>              # ask for a hint
dsoxlab check <lab>             # verify
dsoxlab clean <lab>             # remove what the lab created
```

The `vitrine-*` Kubernetes labs share one kind cluster named `vitrine`, which
stays from one lab to the next.

## Catalog

### Docker on the workstation

| Lab | Topic |
|---|---|
| `docker-premier-conteneur` | Run, stop, remove: three verbs that do not overlap |
| `docker-cycle-de-vie` | The life cycle: restarting is not recreating |
| `docker-garder-ses-donnees` | Keep the data of a container |
| `docker-publier-un-port` | Publish a port |
| `docker-inspecter-un-conteneur` | Interrogate a running container |
| `docker-configurer-un-conteneur` | Configure a container from outside |
| `docker-image-tag-et-digest` | Tag, digest and latest |
| `docker-construire-une-image` | Build your own image |
| `docker-challenge-vitrine` | Ship the storefront on your machine: challenge |
| `docker-reseau-dedie` | Talk to each other by name |
| `docker-premiere-stack-compose` | A first Compose stack |

### The vitrine, from a Pod to Helm

| Lab | Topic |
|---|---|
| `vitrine-premier-contact` | Meet the vitrine cluster |
| `vitrine-pod-seul` | A Pod on its own does not come back |
| `vitrine-deployment` | Describe three Pods and let Kubernetes keep them |
| `vitrine-service-et-port-forward` | Reach the vitrine through a Service |
| `vitrine-configmap-et-secret` | Take the message out of the image |
| `vitrine-probes` | Tell Kubernetes when the vitrine can answer |
| `vitrine-rolling-update-et-retour` | Ship a new version, break it, come back |
| `vitrine-helm-chart-et-rendu` | Complete the chart and render it |
| `vitrine-helm-release-par-environnement` | One chart, two releases |
| `vitrine-helm-upgrade-et-rollback` | Upgrade, roll back, then fix the file |
| `vitrine-challenge-final` | Take over the vitrine: final challenge |

### Kubernetes on kind

| Lab | Topic |
|---|---|
| `k8s-creer-un-cluster-kind` | Create a multi-node kind cluster |
| `k8s-premier-deploiement` | Deploy, expose and scale a first application |
| `k8s-changer-de-contexte` | Switch context and set the default namespace |
| `k8s-observer-la-reconciliation` | Watch the control plane reconcile |
| `cka-deployment-rollout-rollback` | Roll back a stuck rollout, then ship the right version |
| `k8s-challenge-premier-deploiement` | Ship the storefront and bring the stock service back |

## Contributing

Read [`CONTRIBUTING.md`](./CONTRIBUTING.md). In short: a lab is proven **in both
directions** before it is merged, `dsoxlab validate-structure` is green, and the
statement exists in English and in French.

Anything user-facing is bilingual. A document translated on one side only is
reported by the validator, not left to goodwill.

## License

See [`LICENSE`](./LICENSE).
