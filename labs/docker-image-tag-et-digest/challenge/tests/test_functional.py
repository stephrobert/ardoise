"""Tests du lab docker-image-tag-et-digest : état du moteur et réponses HTTP."""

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


def test_fige_est_lance_par_digest() -> None:
    assert _en_marche("fige")["Config"]["Image"].endswith("@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea"), message(
        en="fige must be started with the requested digest.", fr="fige doit être lancé avec le digest demandé.")


def test_le_tag_stable_designe_la_bonne_image() -> None:
    # RepoDigests, et non Id : l'identifiant d'une image change selon le
    # stockage du moteur (containerd ou classique), son digest de dépôt non.
    res = subprocess.run(["docker", "image", "inspect", "lab-web:stable", "--format", "{{json .RepoDigests}}"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert "nginx@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb" in res.stdout, message(
        en="lab-web:stable must name nginx 1.30.5.", fr="lab-web:stable doit désigner nginx 1.30.5.")


def test_l_ancien_est_identifie() -> None:
    attendu = (etat_du_lab() / "ancien").read_text().strip()
    assert _reponse("reponses.txt", "ancien") == attendu, message(
        en="ancien= does not name the container that serves the old version.",
        fr="ancien= ne nomme pas le conteneur qui sert l'ancienne version.")


def test_la_version_est_relevee() -> None:
    assert _reponse("reponses.txt", "version") == "1.29.8", message(
        en="version= is not the version served by the old container.",
        fr="version= n'est pas la version que sert l'ancien conteneur.")
