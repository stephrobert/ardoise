#!/usr/bin/env python3
"""Rejoue les commandes montrées le jour 1 et écrit leurs sorties dans un fichier.

    python3 scripts/relever-jour1.py        # écrit releves-jour1.txt

Il ne touche qu'à ses propres objets (essai-*, la démonstration dsoxlab et le
lab docker-premier-conteneur). Aucun autre conteneur n'est arrêté. La
démonstration est remise à neuf.
"""

# Les commandes sont écrites en entier et cherchées dans le PATH du poste.
# ruff: noqa: E501, S602, S607

from __future__ import annotations

import os
import subprocess
import tempfile
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "releves-jour1.txt"
N29 = "nginx:1.29.8@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea"
N30 = "nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb"
ALPINE = "alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf"
DEMO = Path.home() / ".local/share/dsoxlab/demo/labs/demo/premiers-pas/challenge/work"
NOMS = "essai-web essai-court essai-copie essai-un essai-deux essai-relance essai-digest essai-ancien essai-neuf"
ENV = {**os.environ, "DSOXLAB_LANG": "fr", "COLUMNS": "100"}


def jouer(commande: str, dossier: Path, saisie: str = "") -> str:
    res = subprocess.run(commande, shell=True, cwd=dossier, env=ENV, input=saisie, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False, timeout=900)
    return res.stdout


def main() -> int:
    if subprocess.run("docker version", shell=True, capture_output=True, check=False).returncode != 0:
        print("Docker ne répond pas. Démarrez-le puis relancez.")
        return 1
    deja = jouer(f"docker ps -a --format '{{{{.Names}}}}' | grep -xE '{NOMS.replace(' ', '|')}'", RACINE).split()
    if deja:
        print("Ces conteneurs existent déjà, supprimez-les puis relancez : " + " ".join(deja))
        return 1

    lignes: list[str] = []

    def titre(texte: str) -> None:
        print(texte)
        lignes.append(f"\n=== {texte}")

    def c(commande: str, dossier: Path = RACINE, saisie: str = "") -> None:
        lignes.append(f"$ {commande}\n{jouer(commande, dossier, saisie).rstrip()}")

    def discret(commande: str, dossier: Path = RACINE, saisie: str = "") -> None:
        jouer(commande, dossier, saisie)

    try:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            titre("D0 versions")
            c("docker version")
            c("docker compose version")
            c("dsoxlab --version")
            c("python3 scripts/precharger-les-images.py")

            titre("D1 démonstration notée")
            discret("dsoxlab demo --force", t)
            discret("dsoxlab run premiers-pas", t)
            c("dsoxlab hint premiers-pas", t, "y\n")
            (DEMO / "reponses").mkdir(parents=True, exist_ok=True)
            for nom, mot in (("cours", "catalogue"), ("mission", "challenge"), ("indice", "progression")):
                (DEMO / "reponses" / f"{nom}.txt").write_text(mot + "\n")
            c("dsoxlab check premiers-pas", t)
            c("dsoxlab scores", t)
            c("dsoxlab reset premiers-pas --yes", t)
            c("dsoxlab scores", t)
            c("dsoxlab doctor")
            c("dsoxlab list-labs")

            titre("D2 conteneur, noyau, processus, clean")
            discret("dsoxlab run docker-premier-conteneur")
            c("docker ps -a")
            c("uname -r")
            c(f"docker run --rm {ALPINE} uname -r")
            c(f"docker run -d --name essai-web {N30}")
            time.sleep(2)
            c("ps aux | grep '[n]ginx'")
            c("docker run --name essai-court lab-base:1.0 echo bonjour")
            c("docker ps -a")
            discret("docker rm -f essai-web essai-court")
            c("dsoxlab clean docker-premier-conteneur --yes")
            c("docker ps -a")

            titre("docker cp vers un conteneur arrêté")
            (t / "note.txt").write_text("bonjour depuis le poste\n")
            c(f"docker run -d --name essai-copie {ALPINE} sleep 600", t)
            c("docker stop -t 1 essai-copie", t)
            c("docker cp note.txt essai-copie:/tmp/note.txt", t)
            c("docker start essai-copie", t)
            c("docker exec essai-copie cat /tmp/note.txt", t)

            titre("D8 la date de construction ne change pas")
            (t / "index.html").write_text("<h1>Version 1.0</h1>\n")
            (t / "Dockerfile").write_text(f"FROM {N30}\nCOPY index.html /usr/share/nginx/html/index.html\nRUN date > /usr/share/nginx/html/construit.txt\n")
            discret("docker build -q -t essai-image:1.0 .", t)
            c("docker run -d --name essai-un -p 8501:80 essai-image:1.0")
            time.sleep(3)
            c("curl -s http://localhost:8501/construit.txt")
            c("date")
            c("docker restart essai-un")
            time.sleep(3)
            c("curl -s http://localhost:8501/construit.txt")
            c("docker run -d --name essai-deux -p 8502:80 essai-image:1.0")
            time.sleep(3)
            c("curl -s http://localhost:8502/construit.txt")

            titre("D10 relance automatique")
            c(f"docker run -d --name essai-relance --restart on-failure {ALPINE} sh -c 'sleep 2; exit 1'")
            for _ in range(2):
                time.sleep(10)
                c("docker inspect essai-relance --format '{{.RestartCount}}'")
                c("docker ps -a --filter name=essai-relance")

            titre("tag et digest")
            c(f"docker run -d --name essai-digest {N29}")
            c(f"docker tag {N29} essai-web:prod")
            c("docker run -d --name essai-ancien -p 8301:80 essai-web:prod")
            c(f"docker tag {N30} essai-web:prod")
            c("docker run -d --name essai-neuf -p 8302:80 essai-web:prod")
            time.sleep(2)
            c("docker ps --filter name=essai-")
    finally:
        discret(f"docker rm -f {NOMS}")
        discret("docker rmi essai-image:1.0 essai-web:prod")
        SORTIE.write_text("\n".join(lignes) + "\n")
        print(f"Sorties écrites dans {SORTIE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
