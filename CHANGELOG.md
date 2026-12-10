# Changelog

All notable changes to this catalog are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this catalog
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

**What a version means here.** A catalog is not a library: a MINOR bump adds
labs, a PATCH fixes a statement or a test without changing what a lab proves,
and a MAJOR renames or removes labs, which breaks the progress already recorded
by learners.

## [Unreleased]

### Added

- The catalog skeleton, created by `dsoxlab new catalog`.

### Changed

- One scale for `level` across the catalog: `c1`, `c2`, `c3`. The 21 Kubernetes
  labs carried a module name there (`kubernetes-fundamentals`,
  `workloads-scheduling`), so `dsoxlab list-labs` showed it in place of a level
  and could not compare them with the Docker labs. The module name now lives in
  `track`. First steps are `c1`, building is `c2`, assembling and diagnosing
  (network, Compose, troubleshooting, rollback, challenges) is `c3`. The scale
  is written in `meta.yml`. Seven Docker labs moved to match it: five became
  `c1` (`docker-cycle-de-vie`, `docker-garder-ses-donnees`,
  `docker-publier-un-port`, `docker-inspecter-un-conteneur`,
  `docker-configurer-un-conteneur`) and two became `c3` (`docker-reseau-dedie`,
  `docker-premiere-stack-compose`).
- `difficulty: beginner` on the two Docker labs that had none.
- The four failure messages of `cka-deployment-rollout-rollback` that went
  through a local helper now use `message(en=..., fr=...)` directly, so the
  bilingual check counts them. The text does not change.
