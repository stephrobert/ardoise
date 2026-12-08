"""Tests du lab docker-publier-un-port : état du moteur et réponses HTTP."""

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


def test_guichet_repond() -> None:
    _en_marche("guichet")
    assert "nginx" in _page(8111), message(en="Port 8111 does not serve the nginx page.", fr="Le port 8111 ne sert pas la page de nginx.")


def test_reserve_n_est_pas_publie() -> None:
    assert not _ports(_en_marche("reserve")), message(en="reserve must publish no port.", fr="reserve ne doit publier aucun port.")


def test_caisse_repond() -> None:
    _en_marche("caisse")
    assert "nginx" in _page(8112), message(en="Port 8112 does not serve the nginx page.", fr="Le port 8112 ne sert pas la page de nginx.")


def test_caisse_reste_sur_le_poste() -> None:
    liaisons = _ports(_en_marche("caisse"))
    assert liaisons and all(b["HostIp"] == "127.0.0.1" for b in liaisons), message(
        en="caisse must be published on 127.0.0.1 only.", fr="caisse doit être publié sur 127.0.0.1 seulement.")
