"""Tests du lab docker-garder-ses-donnees : état du moteur et réponses HTTP."""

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


def _volumes() -> list[str]:
    res = subprocess.run(["docker", "volume", "ls", "-q"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    return res.stdout.split()


def _sur_le_volume() -> dict:
    fiche = _en_marche("registre")
    assert any(m.get("Name") == "lab-registre" and m["Destination"] == "/donnees" for m in fiche["Mounts"]), message(
        en="registre must mount the volume lab-registre on /donnees.", fr="registre doit monter le volume lab-registre sur /donnees.")
    return fiche


def test_le_registre_est_recree_sur_le_volume() -> None:
    _sur_le_volume()


def test_les_donnees_sont_retrouvees() -> None:
    _sur_le_volume()
    res = subprocess.run(["docker", "exec", "registre", "cat", "/donnees/clients.txt"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert res.stdout.strip() == (etat_du_lab() / "contenu").read_text().strip(), message(
        en="/donnees/clients.txt is not the original file.", fr="/donnees/clients.txt n'est pas le fichier d'origine.")


def test_le_brouillon_est_supprime() -> None:
    res = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert "brouillon" not in res.stdout.split(), message(en="brouillon still exists.", fr="brouillon existe encore.")


def test_le_volume_du_brouillon_est_garde() -> None:
    res = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert "lab-brouillon" in _volumes() and "brouillon" not in res.stdout.split(), message(
        en="Remove the container brouillon, and keep its volume lab-brouillon.",
        fr="Supprimez le conteneur brouillon, et gardez son volume lab-brouillon.")
