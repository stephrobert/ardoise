"""Le Deployment tourne, un Pod a été remplacé, le fichier a gagné."""

from __future__ import annotations

import json
import subprocess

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

IMAGE = "nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea"


def _deploiement() -> dict:
    trouves = [x for x in _objets("-n", "vitrine", "get", "deployments") if x["metadata"]["name"] == "vitrine"]
    assert trouves, message(en="No Deployment named vitrine.", fr="Aucun Deployment nommé vitrine.")
    return trouves[0]


def _evenements(raison: str) -> list[dict]:
    return [e for e in _objets("-n", "vitrine", "get", "events") if e["reason"] == raison]


def test_le_deployment_tourne() -> None:
    dep = _deploiement()
    assert dep["status"].get("availableReplicas") == 3, message(
        en="3 available replicas expected.", fr="3 réplicas disponibles attendus.")
    assert dep["spec"]["template"]["spec"]["containers"][0]["image"] == IMAGE, message(
        en="Unexpected image.", fr="L'image n'est pas celle du fichier.")
    assert "kubectl.kubernetes.io/last-applied-configuration" in dep["metadata"].get("annotations", {}), message(
        en="The Deployment was not applied from a file: kubectl apply -f app.yaml",
        fr="Le Deployment n'a pas été appliqué depuis un fichier : kubectl apply -f app.yaml")


def test_un_pod_a_ete_remplace() -> None:
    _deploiement()
    # Un Pod arrêté sans que le ReplicaSet l'ait décidé a été supprimé par l'apprenant.
    arretes = {e["involvedObject"]["name"] for e in _evenements("Killing")}
    decides = {e["message"].split()[-1] for e in _evenements("SuccessfulDelete")}
    assert arretes - decides, message(
        en="No Pod of the Deployment was deleted by hand: kubectl delete pod <name>",
        fr="Aucun Pod du Deployment n'a été supprimé à la main : kubectl delete pod <nom>")


def test_le_fichier_a_ramene_le_chiffre() -> None:
    dep = _deploiement()
    messages = [e["message"] for e in _evenements("ScalingReplicaSet")]
    assert any("from 3 to 5" in m for m in messages), message(
        en="The Deployment was never scaled to 5.", fr="Le Deployment n'est jamais passé à 5.")
    assert any("from 5 to 3" in m for m in messages) and dep["spec"]["replicas"] == 3, message(
        en="The Deployment did not come back to 3.", fr="Le Deployment n'est pas revenu à 3.")
