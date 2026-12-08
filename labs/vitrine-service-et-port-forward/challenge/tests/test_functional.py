"""Le Service, le selector faux et la réponse sur le port local."""

from __future__ import annotations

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


def _adresses() -> list[str]:
    tranches = _objets("-n", "vitrine", "get", "endpointslices", "-l", "kubernetes.io/service-name=vitrine")
    return [a for t in tranches for e in t.get("endpoints") or [] if e["conditions"].get("ready") for a in e["addresses"]]


def test_le_service_a_trois_endpoints() -> None:
    assert len(_adresses()) == 3, message(
        en="The vitrine Service does not have 3 ready endpoints.", fr="Le Service vitrine n'a pas 3 endpoints prêts.")
    assert any(d["kind"] == "Service" for d in _fichier()), message(
        en="The Service is not written in app.yaml.", fr="Le Service n'est pas écrit dans app.yaml.")


def test_le_selector_faux_a_ete_observe() -> None:
    assert _adresses(), message(en="Repair the Service first.", fr="Réparez d'abord le Service.")
    texte = _enregistre("casse.txt", "kubectl get endpointslices")
    assert any(li.startswith("vitrine-") and "<unset>" in li for li in texte.splitlines()), message(
        en="casse.txt must show an EndpointSlice with no endpoint.",
        fr="casse.txt doit montrer une EndpointSlice sans endpoint.")


def test_la_reponse_a_ete_lue() -> None:
    texte = _enregistre("reponse.txt", "curl -sI http://localhost:8080")
    assert "200 OK" in texte and "Server: nginx/1.29.8" in texte, message(
        en="reponse.txt does not hold the answer of the vitrine.", fr="reponse.txt ne contient pas la réponse de la vitrine.")
