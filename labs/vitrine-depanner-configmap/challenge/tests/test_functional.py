"""The vitrine does not start: a missing ConfigMap : la vitrine réparée par le fichier, la raison lue, la réponse."""

from __future__ import annotations

import json
import re
import secrets
import subprocess

import yaml

from conftest import kubectl_admin, message, workdir_lab

WORK = workdir_lab(__file__)
NS = "depanner-configmap"
CLIENT = "busybox:1.37@sha256:bdf57e528e45e4433820e045b29b4597825a1c9e38353532d90a01445013f82e"


def _k(*args: str) -> str:
    cmd = [*kubectl_admin("vitrine").split(), "-n", NS, *args]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)  # noqa: S603
    assert res.returncode == 0, message(
        en=f"kubectl failed: {res.stderr.strip()}", fr=f"kubectl a échoué : {res.stderr.strip()}")
    return res.stdout


def _objets(*args: str) -> list[dict]:
    return json.loads(_k(*args, "-o", "json"))["items"]


def _fichier() -> list[dict]:
    chemin = WORK / "app.yaml"
    assert chemin.is_file(), message(en="app.yaml is missing: run `dsoxlab start` again.", fr="app.yaml est absent : relancez `dsoxlab start`.")
    return [d for d in yaml.safe_load_all(chemin.read_text()) if d]


def _conteneur_fichier() -> dict:
    trouves = [d for d in _fichier() if d["kind"] == "Deployment"]
    assert trouves, message(en="The Deployment is missing from app.yaml.", fr="Le Deployment a disparu d'app.yaml.")
    return trouves[0]["spec"]["template"]["spec"]["containers"][0]


def _deploiement_cluster() -> dict:
    trouves = [x for x in _objets("get", "deployments") if x["metadata"]["name"] == "vitrine"]
    assert trouves, message(en="No Deployment named vitrine.", fr="Aucun Deployment nommé vitrine.")
    return trouves[0]


def _disponible(deploiement: dict, attendus: int) -> None:
    etat = deploiement["status"]
    assert etat.get("availableReplicas") == attendus and etat.get("updatedReplicas") == attendus and etat.get("replicas") == attendus, message(
        en=f"{attendus} up-to-date, available Pod(s) expected: the vitrine is not running yet.",
        fr=f"{attendus} Pod(s) à jour et disponible(s) attendu(s) : la vitrine ne tourne pas encore.")


def _octets(quantite: str) -> int:
    unites = {"Ki": 1024, "Mi": 1024**2, "Gi": 1024**3, "Ti": 1024**4, "k": 10**3, "M": 10**6, "G": 10**9, "T": 10**12}
    for suffixe, facteur in unites.items():
        if quantite.endswith(suffixe):
            return int(float(quantite[: -len(suffixe)]) * facteur)
    return int(float(quantite))


def _demande(conteneur: dict) -> int:
    memoire = (conteneur.get("resources") or {}).get("requests", {}).get("memory")
    return _octets(str(memoire)) if memoire else 0


def _nom_configmap(conteneur: dict) -> str:
    for var in conteneur.get("env") or []:
        if var.get("name") == "MESSAGE":
            return (var.get("valueFrom") or {}).get("configMapKeyRef", {}).get("name", "")
    return ""


def test_la_vitrine_est_reparee_par_le_fichier() -> None:
    d = _deploiement_cluster()
    c = d["spec"]["template"]["spec"]["containers"][0]
    nom_cluster = _nom_configmap(c)
    assert nom_cluster == _nom_configmap(_conteneur_fichier()), message(
        en="The ConfigMap name in the cluster is not the one written in app.yaml: apply the file.",
        fr="Le nom de ConfigMap du cluster n'est pas celui d'app.yaml : appliquez le fichier.")
    assert nom_cluster, message(
        en="The MESSAGE variable must still come from a ConfigMap.",
        fr="La variable MESSAGE doit toujours venir d'une ConfigMap.")
    ecrites = [d["metadata"]["name"] for d in _fichier() if d["kind"] == "ConfigMap"]
    assert nom_cluster in ecrites, message(
        en=f"app.yaml does not define a ConfigMap named {nom_cluster}: repair the name in the file.",
        fr=f"app.yaml ne définit aucune ConfigMap nommée {nom_cluster} : réparez le nom dans le fichier.")
    existantes = [x["metadata"]["name"] for x in _objets("get", "configmaps")]
    assert nom_cluster in existantes, message(
        en=f"The ConfigMap {nom_cluster} does not exist in the namespace.",
        fr=f"La ConfigMap {nom_cluster} n'existe pas dans le namespace.")
    _disponible(d, 1)


def test_le_diagnostic_est_ecrit() -> None:
    chemin = WORK / "diagnostic.txt"
    assert chemin.is_file(), message(
        en="diagnostic.txt is missing. Write on one line what you read.",
        fr="diagnostic.txt est absent. Écrivez sur une ligne ce que vous avez lu.")
    texte = chemin.read_text().strip().lower()
    assert texte, message(en="diagnostic.txt is empty.", fr="diagnostic.txt est vide.")
    assert re.search(r"not\W*found|introuvable|configmap", texte), message(
        en="diagnostic.txt must hold the error read in the events (it contains the words configmap and not found).", fr="diagnostic.txt doit contenir l'erreur lue dans les événements (elle contient les mots configmap et not found).")


def test_la_vitrine_repond() -> None:
    nom = f"controle-{secrets.token_hex(3)}"
    base = [*kubectl_admin("vitrine").split(), "-n", NS]
    try:
        lance = subprocess.run([*base, "run", nom, "--restart=Never", f"--image={CLIENT}", "--", "sleep", "300"],  # noqa: S603
                               capture_output=True, text=True, check=False)
        pret = subprocess.run([*base, "wait", "--for=condition=Ready", f"pod/{nom}", "--timeout=120s"],  # noqa: S603
                              capture_output=True, text=True, check=False)
        assert lance.returncode == 0 and pret.returncode == 0, message(
            en="The control Pod could not start in the lab namespace: is the cluster healthy?",
            fr="Le Pod de contrôle n'a pas démarré dans le namespace du lab : le cluster est-il sain ?")
        res = subprocess.run([*base, "exec", nom, "--", "wget", "-qO-", "-T", "10", f"http://vitrine.{NS}"],  # noqa: S603
                             capture_output=True, text=True, check=False)
    finally:
        subprocess.run([*base, "delete", "pod", nom, "--ignore-not-found", "--now"],  # noqa: S603
                       capture_output=True, text=True, check=False)
    assert res.returncode == 0 and "bienvenue" in res.stdout.lower(), message(
        en=f"The vitrine does not answer at http://vitrine.{NS} from a Pod of the cluster.",
        fr=f"La vitrine ne répond pas sur http://vitrine.{NS} depuis un Pod du cluster.")
