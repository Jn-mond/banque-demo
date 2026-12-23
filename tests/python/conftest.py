import csv
import os
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "tools"))


def pytest_configure(config):
    config.addinivalue_line("markers", "regle(*rg): règles de gestion vérifiées par le test")
    config.addinivalue_line("markers", "technique(raison): test sans règle de gestion, et pourquoi")


def defaut_d_etiquette(item, connues: set[str]) -> str | None:
    """Un test cite des règles connues, ou donne sa raison technique."""
    regles = [marque.args for marque in item.iter_markers("regle")]
    raisons = [marque.args for marque in item.iter_markers("technique")]
    if bool(regles) == bool(raisons):
        return "il faut une règle ou une raison technique, et une seule des deux"
    if any(not args or any(rg not in connues for rg in args) for args in regles):
        return "règle absente ou inconnue"
    if any(len(args) != 1 or not str(args[0]).strip() for args in raisons):
        return "technique sans raison"
    return None


def pytest_collection_modifyitems(items):
    with open(RACINE / "specs/regles.csv", encoding="utf-8", newline="") as f:
        connues = {ligne["regle"] for ligne in csv.DictReader(f, delimiter=";")}
    defauts = [f"{item.nodeid} : {defaut}" for item in items if (defaut := defaut_d_etiquette(item, connues))]
    if defauts:
        raise pytest.UsageError("tests mal étiquetés :", *defauts)


@pytest.fixture(scope="session")
def lignes_du_pilote() -> dict[str, list[list[str]]]:
    """Réponses des modules, par type de ligne (D ou F). PILOTE_SORTIE remplace l'exécution."""
    if sortie := os.environ.get("PILOTE_SORTIE"):
        texte = Path(sortie).read_text(encoding="ascii")
    else:
        texte = subprocess.run([RACINE / "build/PGSOCPIL"], capture_output=True, text=True, check=True,
                               env={**os.environ, "COB_LIBRARY_PATH": str(RACINE / "build")}).stdout
    lignes: dict[str, list[list[str]]] = {"D": [], "F": []}
    for ligne in texte.splitlines():
        lignes[ligne[0]].append(ligne[2:].split(" "))
    return lignes
