"""Les deux sondes, et l'effet de chacune quand elle est fausse."""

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


def _saines() -> None:
    c = _conteneur()
    for sonde in ("readinessProbe", "livenessProbe"):
        assert c.get(sonde, {}).get("httpGet", {}).get("port") == 80, message(
            en=f"{sonde} on port 80 expected.", fr=f"{sonde} sur le port 80 attendue.")
    _disponible()


def _lignes(nom: str) -> list[list[str]]:
    texte = _enregistre(nom, "kubectl get pods")
    return [li.split() for li in texte.splitlines() if li.startswith("vitrine-")]


def test_les_deux_sondes_sont_posees() -> None:
    _saines()


def test_la_readiness_fausse_a_ete_observee() -> None:
    _saines()
    assert any(li[1] == "0/1" and li[2] == "Running" for li in _lignes("readiness.txt")), message(
        en="readiness.txt must show a Pod Running but 0/1.", fr="readiness.txt doit montrer un Pod Running mais 0/1.")


def test_la_liveness_fausse_a_ete_observee() -> None:
    _saines()
    assert any(li[3].isdigit() and int(li[3]) > 0 for li in _lignes("liveness.txt")), message(
        en="liveness.txt must show a Pod with RESTARTS above 0.", fr="liveness.txt doit montrer un Pod avec RESTARTS au-dessus de 0.")
