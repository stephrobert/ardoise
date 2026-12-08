"""La mise à jour, la panne par digest inexistant, le retour."""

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

IMAGE = "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb"


def _a_jour() -> None:
    assert _conteneur()["image"] == IMAGE, message(
        en="The cluster does not run 1.30.5.", fr="Le cluster ne tourne pas en 1.30.5.")
    dep = [d for d in _fichier() if d["kind"] == "Deployment"][0]
    assert dep["spec"]["template"]["spec"]["containers"][0]["image"] == IMAGE, message(
        en="app.yaml and the cluster disagree.", fr="app.yaml et le cluster ne disent pas la même chose.")
    _disponible()


def test_la_vitrine_est_en_1_30_5() -> None:
    _a_jour()


def test_la_panne_a_ete_observee() -> None:
    _a_jour()
    lignes = [li.split() for li in _enregistre("panne.txt", "kubectl get pods").splitlines() if li.startswith("vitrine-")]
    assert any(li[2] in ("ImagePullBackOff", "ErrImagePull") for li in lignes) and sum(li[1] == "1/1" for li in lignes) >= 3, message(
        en="panne.txt must show the failing Pod next to three Pods that serve.",
        fr="panne.txt doit montrer le Pod en échec à côté de trois Pods qui servent.")


def test_la_nouvelle_version_a_repondu() -> None:
    _a_jour()
    assert "Server: nginx/1.30.5" in _enregistre("reponse.txt", "curl -sI http://localhost:8080"), message(
        en="reponse.txt does not show nginx/1.30.5.", fr="reponse.txt ne montre pas nginx/1.30.5.")
