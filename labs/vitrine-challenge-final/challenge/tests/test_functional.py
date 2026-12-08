"""Situation de travail finale : les tests lisent le cluster et les fichiers."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import yaml

from conftest import kubeconfig_admin, message, workdir_lab

WORK = workdir_lab(__file__)
KUBE = Path.home() / ".kube"
IMAGE = "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb"
MESSAGE = "Recette, version 2"


def _lire(*cmd: str) -> str:
    res = subprocess.run(list(cmd), capture_output=True, text=True, check=False)  # noqa: S603
    assert res.returncode == 0, message(
        en=f"{cmd[0]} failed: {res.stderr.strip()}", fr=f"{cmd[0]} a échoué : {res.stderr.strip()}")
    return res.stdout


def _helm(*args: str) -> str:
    return _lire("helm", "--kubeconfig", str(kubeconfig_admin("vitrine")), *args)


def _k(*args: str) -> str:
    return _lire("kubectl", "--kubeconfig", str(kubeconfig_admin("vitrine")), *args)


def _valeurs(release: str, namespace: str) -> dict:
    return json.loads(_helm("get", "values", release, "-n", namespace, "-o", "json"))


def test_le_contexte_vise_la_production() -> None:
    vu = json.loads(_lire("kubectl", "--kubeconfig", str(KUBE / "config"), "config", "view", "-o", "json"))
    actif = vu.get("current-context")
    contexte = next((c["context"] for c in vu["contexts"] if c["name"] == actif), {})
    assert actif == "kind-vitrine" and contexte.get("namespace") == "prod", message(
        en="The active context must be kind-vitrine, with prod as its default namespace.",
        fr="Le contexte actif doit être kind-vitrine, avec prod comme namespace par défaut.")


def test_la_production_est_saine() -> None:
    dep = json.loads(_k("-n", "prod", "get", "deployment", "vitrine", "-o", "json"))
    etat = dep["status"]
    comptes = [etat.get(c) for c in ("replicas", "updatedReplicas", "availableReplicas")]
    image = dep["spec"]["template"]["spec"]["containers"][0]["image"]
    assert comptes == [3, 3, 3] and image == IMAGE, message(
        en="Production needs three up-to-date, available Pods on a healthy image.",
        fr="La production doit compter trois Pods à jour et disponibles, sur une image saine.")


def test_le_fichier_de_production_est_corrige() -> None:
    fichier = yaml.safe_load((WORK / "vitrine/values-prod.yaml").read_text())
    assert fichier.get("image") == IMAGE and fichier == _valeurs("vitrine-prod", "prod"), message(
        en="vitrine/values-prod.yaml must hold the healthy image and match the release.",
        fr="vitrine/values-prod.yaml doit contenir l'image saine et concorder avec la release.")


def test_la_recette_affiche_le_nouveau_message() -> None:
    page = _k("-n", "recette", "get", "configmap", "vitrine-page", "-o", "json")
    assert _valeurs("vitrine-recette", "recette").get("message") == MESSAGE and MESSAGE in page, message(
        en=f"The staging release must show: {MESSAGE}", fr=f"La release de recette doit afficher : {MESSAGE}")


def test_le_kubeconfig_recu_est_protege() -> None:
    fichier = KUBE / "vitrine.yaml"
    assert fichier.is_file() and fichier.stat().st_mode & 0o777 == 0o600, message(
        en="~/.kube/vitrine.yaml must be readable and writable by you only.",
        fr="~/.kube/vitrine.yaml ne doit être lisible et modifiable que par vous.")
