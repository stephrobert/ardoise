"""Le chart complété, son rendu, et rien d'installé."""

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

IMAGE = "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb"


def _valeurs_lues() -> None:
    modele = (WORK / "vitrine/templates/app.yaml").read_text()
    for cle in ("message", "replicas", "image"):
        assert f".Values.{cle}" in modele, message(
            en=f"The template does not use .Values.{cle}.", fr=f"Le modèle n'utilise pas .Values.{cle}.")
    objets = {o["kind"]: o for o in _rendu("values-recette.yaml")}
    assert objets["Deployment"]["spec"]["replicas"] == 1 and objets["ConfigMap"]["data"]["message"] == "Recette" \
        and "Recette" in objets["ConfigMap"]["data"]["index.html"], message(
            en="With values-recette.yaml the render must give 1 replica and the message Recette.",
            fr="Avec values-recette.yaml, le rendu doit donner 1 réplica et le message Recette.")


def test_les_trois_valeurs_viennent_des_values() -> None:
    _valeurs_lues()


def test_le_rendu_a_ete_enregistre() -> None:
    _valeurs_lues()
    texte = _enregistre("rendu.yaml", "helm template vitrine ./vitrine -f vitrine/values-prod.yaml")
    assert [d for d in yaml.safe_load_all(texte) if d] == _rendu("values-prod.yaml"), message(
        en="rendu.yaml is not the production render of your chart.", fr="rendu.yaml n'est pas le rendu de production de votre chart.")


def test_rien_n_a_ete_installe() -> None:
    _valeurs_lues()
    assert not _releases(), message(en="A release is installed.", fr="Une release est installée.")
