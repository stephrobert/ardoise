#!/usr/bin/env python3
"""Télécharge d'avance les images que les labs utilisent.

    python3 scripts/precharger-les-images.py            # télécharge
    python3 scripts/precharger-les-images.py --liste    # la liste, sans rien télécharger

La liste est lue dans les labs. Le script peut être relancé : une image déjà
présente n'est pas téléchargée de nouveau.

L'image du nœud kind est téléchargée ici. Les nœuds d'un cluster kind
téléchargent en revanche eux-mêmes les images de leurs Pods : ce script ne peut
pas les leur fournir avant la création du cluster.
"""

# Docker est cherché dans le PATH du poste.
# ruff: noqa: E501, S603, S607

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]

REFERENCE = re.compile(
    r"(?<![\w./-])(nginx|alpine|busybox|kindest/node):([\w][\w.-]*[\w])(@sha256:[0-9a-f]{64})?"
)

# Références volontairement fausses : des pannes que les labs font diagnostiquer.
INTROUVABLES = {"nginx:1.300", "kindest/node:v0.0.0-image-qui-n-existe-pas"}
DIGEST_FAUX = "@sha256:" + "0" * 64


def images_des_labs() -> list[str]:
    """Les références à télécharger, une seule fois chacune."""
    epinglees: dict[str, str] = {}
    simples: set[str] = set()
    for dossier in ("labs", "shared"):
        for fichier in sorted((RACINE / dossier).rglob("*")):
            if not fichier.is_file() or fichier.suffix not in {".yaml", ".yml", ".md", ".py", ""}:
                continue
            for nom, tag, digest in REFERENCE.findall(fichier.read_text(errors="ignore")):
                reference = f"{nom}:{tag}"
                if reference in INTROUVABLES or digest == DIGEST_FAUX:
                    continue
                if digest:
                    # Deux tags du même contenu ne font qu'un téléchargement.
                    cle = nom + digest
                    epinglees[cle] = max(epinglees.get(cle, ""), reference + digest, key=len)
                else:
                    simples.add(reference)
    couvertes = {r.split("@")[0] for r in epinglees.values()}
    # « 1.30 » est déjà couvert par « 1.30.5 » épinglé sur le même contenu.
    couvertes |= {"nginx:1.30"}
    return sorted(set(epinglees.values()) | (simples - couvertes))


def presente(image: str) -> bool:
    # Avec un digest, Docker retrouve l'image sans le tag.
    reference = re.sub(r":[^:@/]+@", "@", image)
    return subprocess.run(["docker", "image", "inspect", reference], capture_output=True, check=False).returncode == 0


def main() -> int:
    images = images_des_labs()
    if "--liste" in sys.argv[1:]:
        print("\n".join(images))
        return 0
    try:
        moteur = subprocess.run(["docker", "version"], capture_output=True, check=False)
    except FileNotFoundError:
        print("Docker n'est pas installé : la commande docker est introuvable.")
        return 1
    if moteur.returncode != 0:
        print("Docker ne répond pas. Démarrez-le, vérifiez que votre compte est dans le groupe docker,")
        print("puis relancez ce script.")
        return 1

    echecs = []
    print(f"{len(images)} images à préparer.")
    for numero, image in enumerate(images, 1):
        court = re.sub(r"(@sha256:[0-9a-f]{12})[0-9a-f]+", r"\1...", image)
        print(f"[{numero}/{len(images)}] {court}", end=" : ", flush=True)
        if presente(image):
            print("déjà là")
            continue
        res = subprocess.run(["docker", "pull", "-q", image], capture_output=True, text=True, check=False)
        if res.returncode == 0:
            print("téléchargée")
        else:
            print("ÉCHEC")
            print("  " + (res.stderr.strip().splitlines() or ["aucun message"])[-1])
            echecs.append(image)

    if echecs:
        print(f"{len(echecs)} image(s) en échec. Vérifiez la connexion, puis relancez ce script.")
        return 1
    print("Toutes les images sont là.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
