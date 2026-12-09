"""The vitrine restarts in a loop: read the previous logs : la vitrine réparée par le fichier, la raison lue, la réponse."""

from __future__ import annotations

import json
import re
import secrets
import subprocess

import yaml

from conftest import kubectl_admin, message, workdir_lab

WORK = workdir_lab(__file__)
NS = "depanner-crashloop"
CLIENT = "busybox:1.37@sha256:bdf57e528e45e4433820e045b29b4597825a1c9e38353532d90a01445013f82e"


def _k(*args: str) -> str:
    cmd = [*kubectl_admin("vitrine").split(), "-n", NS, *args]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)  # noqa: S603
    assert res.returncode == 0, message(
        en=f"kubectl failed: {res.stderr.strip()}", fr=f"kubectl a échoué : {res.stderr.strip()}")
    return res.stdout


def _objets(*args: str) -> list[dict]:
    return json.loads(_k(*args, "-o", "json"))["items"]


def _fichier() -> list[dict]:
    chemin = WORK / "app.yaml"
    assert chemin.is_file(), message(en="app.yaml is missing: run `dsoxlab start` again.", fr="app.yaml est absent : relancez `dsoxlab start`.")
    return [d for d in yaml.safe_load_all(chemin.read_text()) if d]


def _conteneur_fichier() -> dict:
    trouves = [d for d in _fichier() if d["kind"] == "Deployment"]
    assert trouves, message(en="The Deployment is missing from app.yaml.", fr="Le Deployment a disparu d'app.yaml.")
    return trouves[0]["spec"]["template"]["spec"]["containers"][0]


def _deploiement_cluster() -> dict:
    trouves = [x for x in _objets("get", "deployments") if x["metadata"]["name"] == "vitrine"]
    assert trouves, message(en="No Deployment named vitrine.", fr="Aucun Deployment nommé vitrine.")
    return trouves[0]


def _disponible(deploiement: dict, attendus: int) -> None:
    etat = deploiement["status"]
    assert etat.get("availableReplicas") == attendus and etat.get("updatedReplicas") == attendus and etat.get("replicas") == attendus, message(
        en=f"{attendus} up-to-date, available Pod(s) expected: the vitrine is not running yet.",
        fr=f"{attendus} Pod(s) à jour et disponible(s) attendu(s) : la vitrine ne tourne pas encore.")


def _octets(quantite: str) -> int:
    unites = {"Ki": 1024, "Mi": 1024**2, "Gi": 1024**3, "Ti": 1024**4, "k": 10**3, "M": 10**6, "G": 10**9, "T": 10**12}
    for suffixe, facteur in unites.items():
        if quantite.endswith(suffixe):
            return int(float(quantite[: -len(suffixe)]) * facteur)
    return int(float(quantite))


def _demande(conteneur: dict) -> int:
    memoire = (conteneur.get("resources") or {}).get("requests", {}).get("memory")
    return _octets(str(memoire)) if memoire else 0


def test_la_vitrine_est_reparee_par_le_fichier() -> None:
    d = _deploiement_cluster()
    c = d["spec"]["template"]["spec"]["containers"][0]
    fichier = _conteneur_fichier()
    for champ in ("command", "args"):
        assert c.get(champ) == fichier.get(champ), message(
            en="The args in the cluster are not the ones written in app.yaml: apply the file.",
            fr="Les args du cluster ne sont pas ceux d'app.yaml : appliquez le fichier.")
    lancement = " ".join([*(c.get("command") or []), *(c.get("args") or [])])
    assert "vitrine.conf" not in lancement, message(
        en="The container still starts nginx with a configuration file that does not exist.",
        fr="Le conteneur lance toujours nginx avec un fichier de configuration qui n'existe pas.")
    _disponible(d, 1)


def test_le_diagnostic_est_ecrit() -> None:
    chemin = WORK / "diagnostic.txt"
    assert chemin.is_file(), message(
        en="diagnostic.txt is missing. Write on one line what you read.",
        fr="diagnostic.txt est absent. Écrivez sur une ligne ce que vous avez lu.")
    texte = chemin.read_text().strip().lower()
    assert texte, message(en="diagnostic.txt is empty.", fr="diagnostic.txt est vide.")
    assert re.search(r"emerg|no such file|vitrine\.conf", texte), message(
        en="diagnostic.txt must hold the error line the container wrote before it stopped (kubectl logs --previous).", fr="diagnostic.txt doit contenir la ligne d'erreur écrite par le conteneur avant son arrêt (kubectl logs --previous).")


def test_la_vitrine_repond() -> None:
    nom = f"controle-{secrets.token_hex(3)}"
    base = [*kubectl_admin("vitrine").split(), "-n", NS]
    try:
        lance = subprocess.run([*base, "run", nom, "--restart=Never", f"--image={CLIENT}", "--", "sleep", "300"],  # noqa: S603
                               capture_output=True, text=True, check=False)
        pret = subprocess.run([*base, "wait", "--for=condition=Ready", f"pod/{nom}", "--timeout=120s"],  # noqa: S603
                              capture_output=True, text=True, check=False)
        assert lance.returncode == 0 and pret.returncode == 0, message(
            en="The control Pod could not start in the lab namespace: is the cluster healthy?",
            fr="Le Pod de contrôle n'a pas démarré dans le namespace du lab : le cluster est-il sain ?")
        res = subprocess.run([*base, "exec", nom, "--", "wget", "-qO-", "-T", "10", f"http://vitrine.{NS}"],  # noqa: S603
                             capture_output=True, text=True, check=False)
    finally:
        subprocess.run([*base, "delete", "pod", nom, "--ignore-not-found", "--now"],  # noqa: S603
                       capture_output=True, text=True, check=False)
    assert res.returncode == 0 and "nginx" in res.stdout.lower(), message(
        en=f"The vitrine does not answer at http://vitrine.{NS} from a Pod of the cluster.",
        fr=f"La vitrine ne répond pas sur http://vitrine.{NS} depuis un Pod du cluster.")
