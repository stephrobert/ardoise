"""La ConfigMap montée, la variable après redémarrage, le Secret décodé."""

from __future__ import annotations

import base64
import json
import subprocess

import yaml

from conftest import kubectl_admin, message, workdir_lab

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


def _donnees() -> dict:
    trouves = [x for x in _objets("-n", "vitrine", "get", "configmaps") if x["metadata"]["name"] == "vitrine-page"]
    assert trouves, message(en="No ConfigMap named vitrine-page.", fr="Aucune ConfigMap nommée vitrine-page.")
    return trouves[0]["data"]


def test_la_page_vient_de_la_configmap() -> None:
    page = _donnees()["index.html"].strip()
    assert page != "<h1>Bienvenue</h1>", message(en="Change the message.", fr="Changez le message.")
    assert any(m.get("mountPath") == "/usr/share/nginx/html" for m in _conteneur().get("volumeMounts") or []), message(
        en="The ConfigMap is not mounted.", fr="La ConfigMap n'est pas montée.")
    assert _enregistre("page.txt", "curl -s http://localhost:8080").strip() == page, message(
        en="page.txt is not the page of the ConfigMap.", fr="page.txt n'est pas la page de la ConfigMap.")


def test_la_variable_a_suivi_le_redemarrage() -> None:
    voulu = _donnees()["message"]
    assert _enregistre("avant.txt", "kubectl exec deploy/vitrine -- printenv MESSAGE").strip() == "Bienvenue", message(
        en="avant.txt must hold the old value, read before the restart.",
        fr="avant.txt doit contenir l'ancienne valeur, lue avant le redémarrage.")
    apres = _enregistre("apres.txt", "kubectl exec deploy/vitrine -- printenv MESSAGE").strip()
    lue = _k("-n", "vitrine", "exec", "deploy/vitrine", "--", "printenv", "MESSAGE").strip()
    assert voulu != "Bienvenue" and apres == voulu == lue, message(
        en="The Pods do not hold the new value yet: kubectl rollout restart deployment/vitrine",
        fr="Les Pods n'ont pas la nouvelle valeur : kubectl rollout restart deployment/vitrine")


def test_le_secret_a_ete_lu() -> None:
    trouves = [x for x in _objets("-n", "vitrine", "get", "secrets") if x["metadata"]["name"] == "vitrine-acces"]
    assert trouves, message(en="No Secret named vitrine-acces.", fr="Aucun Secret nommé vitrine-acces.")
    clair = base64.b64decode(trouves[0]["data"]["motdepasse"]).decode()
    assert _enregistre("secret.txt", "... | base64 -d").strip() == clair, message(
        en="secret.txt is not the decoded value.", fr="secret.txt n'est pas la valeur décodée.")
