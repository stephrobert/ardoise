"""Tests du lab docker-configurer-un-conteneur : état du moteur et réponses HTTP."""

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


def _montage() -> dict:
    for m in _en_marche("affiche")["Mounts"]:
        if m["Type"] == "bind" and m["Destination"] == "/usr/share/nginx/html" and m["Source"] == str((WORK / "page").resolve()):
            return m
    raise AssertionError(message(
        en="affiche must mount your page folder on /usr/share/nginx/html.",
        fr="affiche doit monter votre dossier page sur /usr/share/nginx/html."))


def test_la_page_est_servie() -> None:
    _en_marche("affiche")
    assert "Guichet ouvert" in _page(8211), message(en="The page must contain: Guichet ouvert", fr="La page doit contenir : Guichet ouvert")


def test_la_variable_est_donnee() -> None:
    assert "SERVICE=guichet" in _en_marche("affiche")["Config"]["Env"], message(
        en="The variable SERVICE=guichet is missing.", fr="La variable SERVICE=guichet manque.")


def test_la_page_vient_du_poste() -> None:
    _montage()


def test_le_montage_est_en_lecture_seule() -> None:
    assert not _montage()["RW"], message(en="The mount must be read-only.", fr="Le montage doit être en lecture seule.")
