"""Tests du lab docker-reseau-dedie : état du moteur et réponses HTTP."""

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


def _reseaux(nom: str) -> list[str]:
    return list(_en_marche(nom)["NetworkSettings"]["Networks"])


def test_le_reseau_existe() -> None:
    res = subprocess.run(["docker", "network", "inspect", "lab-reseau"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert res.returncode == 0, message(en="No network lab-reseau.", fr="Pas de réseau lab-reseau.")


def test_annuaire_est_branche() -> None:
    assert "lab-reseau" in _reseaux("annuaire"), message(en="annuaire is not on lab-reseau.", fr="annuaire n'est pas sur lab-reseau.")


def test_visiteur_joint_annuaire_par_son_nom() -> None:
    res = subprocess.run(["docker", "exec", "visiteur", "wget", "-qO-", "-T", "3", "http://annuaire"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert res.returncode == 0, message(en="visiteur cannot reach http://annuaire.", fr="visiteur ne joint pas http://annuaire.")


def test_neuf_est_lance_sur_le_reseau() -> None:
    assert _reseaux("neuf") == ["lab-reseau"], message(
        en="neuf must be started on lab-reseau only (--network).", fr="neuf doit être lancé sur lab-reseau seulement (--network).")
