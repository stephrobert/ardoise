"""Tests du lab docker-challenge-vitrine : état du moteur et réponses HTTP."""

from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request

from conftest import etat_du_lab, message, workdir_lab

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


def test_etal_tourne_sur_l_image_demandee() -> None:
    assert _en_marche("etal")["Config"]["Image"].endswith("@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb"), message(
        en="etal must be started with the requested digest.", fr="etal doit être lancé avec le digest demandé.")


def test_la_page_est_servie() -> None:
    _en_marche("etal")
    assert "La vitrine est ouverte" in _page(8401), message(
        en="The page on port 8401 must contain: La vitrine est ouverte",
        fr="La page du port 8401 doit contenir : La vitrine est ouverte")


def test_le_volume_est_attache() -> None:
    assert any(m.get("Name") == "etal-donnees" and m["Destination"] == "/donnees" for m in _en_marche("etal")["Mounts"]), message(
        en="The volume etal-donnees must be mounted on /donnees.", fr="Le volume etal-donnees doit être monté sur /donnees.")


def test_le_comptoir_est_remis_en_service() -> None:
    fiche = _en_marche("comptoir")
    assert fiche["Id"] == (etat_du_lab() / "comptoir-id").read_text().strip(), message(
        en="comptoir was recreated. Reset the lab, then repair the existing container.",
        fr="comptoir a été recréé. Réinitialisez le lab, puis réparez le conteneur existant.")


def test_la_cause_est_notee() -> None:
    assert "/srv/ouvert" in _reponse("reponses.txt", "cause"), message(
        en="cause= must name what is missing. The container said it before stopping.",
        fr="cause= doit nommer ce qui manque. Le conteneur l'a dit avant de s'arrêter.")
