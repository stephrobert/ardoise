"""Deux releases du même chart."""

from __future__ import annotations

import json
import subprocess

import yaml

from conftest import kubeconfig_admin, kubectl_admin, message, workdir_lab

WORK = workdir_lab(__file__)


def _k(*args: str) -> str:
    cmd = [*kubectl_admin("vitrine").split(), *args]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)  # noqa: S603
    assert res.returncode == 0, message(
        en=f"kubectl failed: {res.stderr.strip()}", fr=f"kubectl a échoué : {res.stderr.strip()}")
    return res.stdout


def _objets(*args: str) -> list[dict]:
    return json.loads(_k(*args, "-o", "json"))["items"]


def _enregistre(nom: str, commande: str) -> str:
    fichier = WORK / nom
    assert fichier.is_file(), message(
        en=f"{nom} is missing. Save the output: {commande} > {nom}",
        fr=f"{nom} est absent. Enregistrez la sortie : {commande} > {nom}")
    return fichier.read_text()


def _vitrine() -> dict:
    trouves = [x for x in _objets("-n", "vitrine", "get", "deployments") if x["metadata"]["name"] == "vitrine"]
    assert trouves, message(en="No Deployment named vitrine.", fr="Aucun Deployment nommé vitrine.")
    return trouves[0]


def _conteneur() -> dict:
    return _vitrine()["spec"]["template"]["spec"]["containers"][0]


def _disponible() -> None:
    etat = _vitrine()["status"]
    assert etat.get("availableReplicas") == 3 and etat.get("updatedReplicas") == 3 and etat.get("replicas") == 3, message(
        en="3 up-to-date, available Pods expected.", fr="3 Pods à jour et disponibles attendus.")


def _fichier() -> list[dict]:
    return [d for d in yaml.safe_load_all((WORK / "app.yaml").read_text()) if d]


def _helm(*args: str) -> str:
    cmd = ["helm", "--kubeconfig", str(kubeconfig_admin("vitrine")), *args]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)  # noqa: S603
    assert res.returncode == 0, message(
        en=f"helm failed: {res.stderr.strip()}", fr=f"helm a échoué : {res.stderr.strip()}")
    return res.stdout


def _releases() -> dict[str, dict]:
    return {r["name"]: r for r in json.loads(_helm("list", "-A", "-o", "json"))}


def _rendu(values: str) -> list[dict]:
    texte = _helm("template", "essai", str(WORK / "vitrine"), "-f", str(WORK / "vitrine" / values))
    return [d for d in yaml.safe_load_all(texte) if d]


def _release(nom: str, namespace: str, msg: str, replicas: int) -> None:
    r = _releases().get(nom)
    assert r and r["namespace"] == namespace and r["status"] == "deployed", message(
        en=f"No deployed release {nom} in {namespace}.", fr=f"Pas de release {nom} déployée dans {namespace}.")
    lues = json.loads(_helm("get", "values", nom, "-n", namespace, "-o", "json"))
    assert lues.get("message") == msg and lues.get("replicas") == replicas, message(
        en=f"{nom} does not use its values file.", fr=f"{nom} n'utilise pas son fichier de values.")
    dep = _objets("-n", namespace, "get", "deployments")[0]
    assert dep["status"].get("availableReplicas") == replicas, message(
        en=f"{replicas} available Pods expected in {namespace}.", fr=f"{replicas} Pods disponibles attendus dans {namespace}.")


def test_la_recette_est_installee() -> None:
    _release("vitrine-recette", "recette", "Recette", 1)


def test_la_production_est_installee() -> None:
    _release("vitrine-prod", "prod", "Bienvenue", 3)


def test_les_deux_ont_repondu() -> None:
    assert "Recette" in _enregistre("recette.txt", "curl -s http://localhost:8080"), message(
        en="recette.txt does not show the staging page.", fr="recette.txt ne montre pas la page de recette.")
    assert "Bienvenue" in _enregistre("prod.txt", "curl -s http://localhost:8081"), message(
        en="prod.txt does not show the production page.", fr="prod.txt ne montre pas la page de production.")
