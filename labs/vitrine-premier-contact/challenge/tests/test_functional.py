"""Les nœuds, leurs conteneurs et le control plane ont été lus."""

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


def _noms_des_noeuds() -> list[str]:
    noeuds = _objets("get", "nodes")
    prets = [n["metadata"]["name"] for n in noeuds
             if any(c["type"] == "Ready" and c["status"] == "True" for c in n["status"]["conditions"])]
    assert len(prets) == 3, message(
        en=f"3 Ready nodes expected, got {len(prets)}.", fr=f"3 nœuds Ready attendus, {len(prets)} trouvés.")
    return prets


def test_les_trois_noeuds_ont_ete_lus() -> None:
    texte = _enregistre("noeuds.txt", "kubectl get nodes")
    for nom in _noms_des_noeuds():
        assert nom in texte, message(en=f"{nom} is not in noeuds.txt.", fr=f"{nom} n'est pas dans noeuds.txt.")


def test_les_noeuds_sont_des_conteneurs() -> None:
    texte = _enregistre("conteneurs.txt", "docker ps")
    for nom in _noms_des_noeuds():
        assert nom in texte, message(
            en=f"{nom} is not in conteneurs.txt.", fr=f"{nom} n'est pas dans conteneurs.txt.")


def test_les_pods_du_control_plane_ont_ete_lus() -> None:
    texte = _enregistre("systeme.txt", "kubectl get pods -n kube-system")
    pods = {p["metadata"]["name"]: p["status"]["phase"] for p in _objets("get", "pods", "-n", "kube-system")}
    for piece in ("kube-apiserver", "kube-scheduler", "kube-controller-manager", "etcd"):
        nom = f"{piece}-vitrine-control-plane"
        assert pods.get(nom) == "Running", message(en=f"{nom} is not Running.", fr=f"{nom} n'est pas Running.")
        assert nom in texte, message(en=f"{nom} is not in systeme.txt.", fr=f"{nom} n'est pas dans systeme.txt.")
