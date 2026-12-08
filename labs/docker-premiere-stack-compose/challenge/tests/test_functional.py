"""Tests du lab docker-premiere-stack-compose : état du moteur et réponses HTTP."""

from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request

from conftest import message, workdir_lab

WORK = workdir_lab(__file__)


def _fiche(nom: str) -> dict:
    res = subprocess.run(["docker", "inspect", "--type", "container", nom], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert res.returncode == 0, message(en=f"No container named {nom}.", fr=f"Aucun conteneur nommé {nom}.")
    return json.loads(res.stdout)[0]


def _en_marche(nom: str) -> dict:
    fiche = _fiche(nom)
    assert fiche["State"]["Running"], message(en=f"{nom} is not running.", fr=f"{nom} ne tourne pas.")
    return fiche


def _page(port: int) -> str:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as reponse:  # noqa: S310
            return reponse.read().decode(errors="replace")
    except (urllib.error.URLError, OSError) as erreur:
        raise AssertionError(message(
            en=f"Nothing answers on http://localhost:{port} ({erreur}).",
            fr=f"Rien ne répond sur http://localhost:{port} ({erreur}).")) from None


def _ports(fiche: dict) -> list[dict]:
    return [b for liaisons in (fiche["NetworkSettings"]["Ports"] or {}).values() for b in (liaisons or [])]


def _reponse(fichier: str, cle: str) -> str:
    chemin = WORK / fichier
    if not chemin.is_file():
        return ""
    for ligne in chemin.read_text().splitlines():
        if ligne.startswith(f"{cle}="):
            return ligne.split("=", 1)[1].strip()
    return ""


def _service(nom: str) -> dict:
    res = subprocess.run(["docker", "ps", "-q", "--filter", "label=com.docker.compose.project=lab-stack",  # noqa: S603, S607
                          "--filter", f"label=com.docker.compose.service={nom}"], capture_output=True, text=True, check=False)
    assert res.stdout.split(), message(
        en=f"The service {nom} of the stack lab-stack is not running.", fr=f"Le service {nom} de la stack lab-stack ne tourne pas.")
    return _fiche(res.stdout.split()[0])


def test_la_stack_vient_de_votre_fichier() -> None:
    for nom in ("web", "client"):
        assert _service(nom)["Config"]["Labels"]["com.docker.compose.project.working_dir"] == str(WORK.resolve()), message(
            en="The stack must be started from challenge/work.", fr="La stack doit être démarrée depuis challenge/work.")


def test_la_page_est_servie() -> None:
    _service("web")
    assert "Stack en service" in _page(8611), message(en="The page must contain: Stack en service", fr="La page doit contenir : Stack en service")


def test_les_images_sont_epinglees() -> None:
    for nom in ("web", "client"):
        assert "@sha256:" in _service(nom)["Config"]["Image"], message(
            en=f"The image of {nom} must be pinned by digest.", fr=f"L'image de {nom} doit être fixée par digest.")


def test_client_joint_web() -> None:
    res = subprocess.run(["docker", "exec", _service("client")["Id"], "wget", "-qO-", "-T", "3", "http://web"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert res.returncode == 0, message(en="client cannot reach http://web.", fr="client ne joint pas http://web.")
