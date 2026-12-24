"""Une version livrée porte partout le même numéro, et la recette lance tous les tests."""

import re
from pathlib import Path

import pytest

import livraison

RACINE = Path(__file__).resolve().parents[2]
JOURNAL = """# Journal des versions

## [Non publié]

- À venir.

## [0.2.0] - 2027-01-04

- Deuxième.

## [0.1.0] - 2026-12-24

- Première.
"""
PROGRAMME = "       01  W-VERSION                PIC X(11) VALUE '{}'.\n"


def projet(dossier, journal=JOURNAL, versions=("00.02.00", "00.02.00")):
    (dossier / "src/batch").mkdir(parents=True)
    (dossier / "CHANGELOG.md").write_text(journal, encoding="utf-8")
    for rang, version in enumerate(versions):
        texte = PROGRAMME.format(version) if version else "       01  W-AUTRE  PIC X.\n"
        (dossier / f"src/batch/PGSOCXX{rang}.cbl").write_text(texte, encoding="utf-8")
    return dossier


@pytest.mark.technique("Une version incohérente ne doit pas être livrée")
def test_une_version_coherente_est_acceptee(tmp_path):
    assert livraison.ecarts(projet(tmp_path), "0.2.0") == []


@pytest.mark.technique("Les notes de la version livrée ne contiennent que ses lignes")
def test_les_notes_sont_celles_de_la_version():
    assert livraison.notes(JOURNAL, "0.2.0") == "- Deuxième."
    assert livraison.notes(JOURNAL, "0.1.0") == "- Première."


@pytest.mark.technique("Une version incohérente ne doit pas être livrée")
@pytest.mark.parametrize(("version", "journal", "versions", "ecart"), [
    ("0.2", JOURNAL, ("00.02.00",), "numéro de version"),
    ("0.02.0", JOURNAL, ("00.02.00",), "numéro de version"),
    ("0.100.0", JOURNAL, ("00.02.00",), "numéro de version"),
    ("0.3.0", JOURNAL, ("00.03.00",), "pas de section [0.3.0]"),
    ("0.1.0", JOURNAL, ("00.01.00",), "n'est pas la plus récente"),
    ("0.2.0", JOURNAL.replace("2027-01-04", "2027-02-30"), ("00.02.00",), "date"),
    ("0.2.0", JOURNAL.replace("- Deuxième.", ""), ("00.02.00",), "vide"),
    ("0.2.0", JOURNAL, ("00.02.00", "00.01.00"), "PGSOCXX1"),
    ("0.2.0", JOURNAL, ("00.02.00", None), "PGSOCXX1"),
    ("0.2.0", JOURNAL, (), "aucun programme"),
])
def test_chaque_ecart_de_version_est_vu(tmp_path, version, journal, versions, ecart):
    ecarts = livraison.ecarts(projet(tmp_path, journal, versions), version)
    assert len(ecarts) == 1 and ecart in ecarts[0]


@pytest.mark.technique("La trace d'un passage donne la version du programme : elle doit être celle du journal")
def test_les_programmes_portent_la_derniere_version_du_journal():
    derniere = livraison.derniere_version((RACINE / "CHANGELOG.md").read_text(encoding="utf-8"))
    assert livraison.ecarts(RACINE, derniere) == []


@pytest.mark.technique("Un test Db2 oublié dans la recette laisserait partir une version non vérifiée")
def test_la_recette_lance_les_memes_series_que_la_ci():
    def series(nom):
        texte = (RACINE / ".github/workflows" / nom).read_text(encoding="utf-8")
        return re.findall(r"^ {10}- (test_.*)$", texte, re.M)
    assert series("release.yml") == series("ci.yml") != []
