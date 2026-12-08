"""Tests du lab docker-construire-une-image : état du moteur et réponses HTTP."""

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


def _image() -> None:
    res = subprocess.run(["docker", "image", "inspect", "lab-livre:1.0"], capture_output=True, text=True, check=False)  # noqa: S603, S607
    assert res.returncode == 0, message(en="No image lab-livre:1.0.", fr="Pas d'image lab-livre:1.0.")


def test_l_image_est_construite() -> None:
    _image()


def test_la_base_est_epinglee() -> None:
    fichier = WORK / "Dockerfile"
    assert fichier.is_file() and any(li.split()[:1] == ["FROM"] and li.split()[1].endswith("@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb") for li in fichier.read_text().splitlines()), message(
        en="The Dockerfile must start FROM the requested image, with its digest.",
        fr="Le Dockerfile doit partir (FROM) de l'image demandée, avec son digest.")


def test_la_page_est_servie() -> None:
    assert _en_marche("livre")["Config"]["Image"] == "lab-livre:1.0", message(
        en="livre must run the image lab-livre:1.0.", fr="livre doit tourner sur l'image lab-livre:1.0.")
    assert "Livraison prete" in _page(8511), message(en="The page must contain: Livraison prete", fr="La page doit contenir : Livraison prete")


def test_la_page_est_dans_l_image() -> None:
    _image()
    res = subprocess.run(["docker", "run", "--rm", "--entrypoint", "cat", "lab-livre:1.0", "/usr/share/nginx/html/index.html"],  # noqa: S603, S607
                         capture_output=True, text=True, check=False)
    assert "Livraison prete" in res.stdout and not _en_marche("livre")["Mounts"], message(
        en="The page must be copied into the image, not mounted.", fr="La page doit être copiée dans l'image, pas montée.")
