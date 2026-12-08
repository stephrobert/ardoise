"""Le Pod vitrine a existé, puis a disparu sans remplaçant."""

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


def _evenements() -> list[dict]:
    return [e for e in _objets("-n", "vitrine", "get", "events")
            if e["involvedObject"]["kind"] == "Pod" and e["involvedObject"]["name"] == "vitrine"]


def _a_demarre() -> None:
    raisons = {e["reason"] for e in _evenements()}
    assert "Started" in raisons, message(
        en="No Pod named vitrine has started since the lab was prepared.",
        fr="Aucun Pod nommé vitrine n'a démarré depuis la préparation du lab.")


def test_le_pod_a_tourne() -> None:
    _a_demarre()
    assert any(IMAGE in e.get("message", "") for e in _evenements()), message(
        en=f"The vitrine Pod did not use the image {IMAGE}.",
        fr=f"Le Pod vitrine n'a pas utilisé l'image {IMAGE}.")


def test_son_adresse_a_ete_relevee() -> None:
    _a_demarre()
    texte = _enregistre("pod.txt", "kubectl get pods -o wide")
    lignes = [li.split() for li in texte.splitlines() if li.startswith("vitrine ")]
    assert lignes and "Running" in lignes[0] and any(m.startswith("10.244.") for m in lignes[0]), message(
        en="pod.txt does not show a Running vitrine Pod with its IP.",
        fr="pod.txt ne montre pas un Pod vitrine Running avec son IP.")


def test_le_pod_supprime_ne_revient_pas() -> None:
    _a_demarre()
    noms = [p["metadata"]["name"] for p in _objets("-n", "vitrine", "get", "pods")]
    assert "vitrine" not in noms, message(
        en="The vitrine Pod still exists.", fr="Le Pod vitrine existe toujours.")
