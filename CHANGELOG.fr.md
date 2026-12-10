# Journal des modifications

Les changements notables de ce catalogue sont consignés ici. Le format suit
[Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), et ce catalogue suit
le [versionnage sémantique](https://semver.org/lang/fr/).

**Ce qu'une version veut dire ici.** Un catalogue n'est pas une bibliothèque :
un incrément MINEUR ajoute des labs, un CORRECTIF corrige un énoncé ou un test
sans changer ce qu'un lab prouve, et un incrément MAJEUR renomme ou retire des
labs, ce qui casse la progression déjà enregistrée des apprenants.

## [Non publié]

### Ajouté

- Le squelette du catalogue, créé par `dsoxlab new catalog`.

### Modifié

- Une seule échelle pour `level` dans tout le catalogue : `c1`, `c2`, `c3`. Les
  21 labs Kubernetes y portaient un nom de module (`kubernetes-fundamentals`,
  `workloads-scheduling`) : `dsoxlab list-labs` l'affichait à la place d'un
  niveau et ne permettait pas de les comparer aux labs Docker. Le nom du module
  est maintenant dans `track`. Les premiers gestes sont `c1`, construire est
  `c2`, assembler et diagnostiquer (réseau, Compose, dépannage, retour arrière,
  épreuves) est `c3`. L'échelle est écrite dans `meta.yml`. Sept labs Docker ont
  bougé pour la respecter : cinq passent en `c1` (`docker-cycle-de-vie`,
  `docker-garder-ses-donnees`, `docker-publier-un-port`,
  `docker-inspecter-un-conteneur`, `docker-configurer-un-conteneur`) et deux en
  `c3` (`docker-reseau-dedie`, `docker-premiere-stack-compose`).
- `difficulty: beginner` sur les deux labs Docker qui n'en avaient pas.
- Les quatre messages d'échec de `cka-deployment-rollout-rollback` qui passaient
  par une fonction locale utilisent maintenant `message(en=..., fr=...)`
  directement, pour que la mesure de bilinguisme les compte. Le texte ne change
  pas.
