"""Upgrade, panne, rollback, correction du fichier."""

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


def _historique() -> list[dict]:
    assert "vitrine-prod" in _releases(), message(en="No release vitrine-prod.", fr="Pas de release vitrine-prod.")
    return json.loads(_helm("history", "vitrine-prod", "-n", "prod", "-o", "json"))


def _valeurs() -> dict:
    return json.loads(_helm("get", "values", "vitrine-prod", "-n", "prod", "-o", "json"))


def test_le_nouveau_message_est_en_production() -> None:
    assert len(_historique()) > 1 and _valeurs().get("message") not in (None, "Bienvenue"), message(
        en="The production release still shows the first message.", fr="La production affiche toujours le premier message.")


def test_un_rollback_a_eu_lieu() -> None:
    assert any(h["description"].startswith("Rollback to") for h in _historique()), message(
        en="No rollback in the history.", fr="Aucun rollback dans l'historique.")
    lignes = [li.split() for li in _enregistre("panne.txt", "kubectl get pods -n prod").splitlines() if li.startswith("vitrine-")]
    assert any(li[2] in ("ImagePullBackOff", "ErrImagePull") for li in lignes), message(
        en="panne.txt must show the failing Pod.", fr="panne.txt doit montrer le Pod en échec.")


def test_le_fichier_et_la_release_concordent() -> None:
    historique = _historique()
    assert any(h["description"].startswith("Rollback to") for h in historique) \
        and historique[-1]["description"] == "Upgrade complete", message(
            en="Finish with an upgrade made after the rollback.", fr="Terminez par un upgrade fait après le rollback.")
    fichier = yaml.safe_load((WORK / "vitrine/values-prod.yaml").read_text())
    assert fichier == _valeurs() and fichier["image"] == IMAGE, message(
        en="values-prod.yaml and the release disagree.", fr="values-prod.yaml et la release ne disent pas la même chose.")
    dep = _objets("-n", "prod", "get", "deployments")[0]["status"]
    assert dep.get("availableReplicas") == 3 and dep.get("replicas") == 3, message(
        en="3 available Pods expected in prod.", fr="3 Pods disponibles attendus dans prod.")
