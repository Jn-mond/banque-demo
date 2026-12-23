"""Un test sans règle ne passe pas inaperçu."""

import pytest

import tracabilite
from conftest import defaut_d_etiquette

pytestmark = pytest.mark.technique("Contrôle du lien entre tests et règles, méthode, section 2")


class FauxTest:
    def __init__(self, **marques):
        self.marques = marques

    def iter_markers(self, nom):
        return [pytest.Mark(nom, self.marques[nom], {}, _ispytest=True)] if nom in self.marques else []


@pytest.mark.parametrize(("marques", "conforme"), [
    ({"regle": ("SOC-RG-07",)}, True), ({"technique": ("raison",)}, True), ({}, False), ({"regle": ()}, False),
    ({"regle": ("SOC-RG-99",)}, False), ({"technique": (" ",)}, False),
    ({"regle": ("SOC-RG-07",), "technique": ("raison",)}, False)])
def test_etiquettes_python(marques, conforme):
    assert (defaut_d_etiquette(FauxTest(**marques), {"SOC-RG-07"}) is None) is conforme


def test_scenario_sans_regle_est_vu():
    texte = ("Feature: f\n  Scenario: nu\n    Given a\n"
             "  @SOC-RG-07\n  Scenario: suivi\n    Given a\n")
    assert tracabilite.scenarios_sans_regle(texte) == ["nu"]


def test_cas_cobol_sans_regle_est_vu():
    texte = ("           05 FILLER PIC X(40) VALUE\n              'SOC-RG-07 suivi'.\n"
             "           05 FILLER PIC X(40) VALUE\n              'nu'.\n")
    assert tracabilite.cas_cobol_sans_regle(texte) == ["nu"]
    assert tracabilite.cas_cobol_sans_regle("") == ["aucun cas trouvé"]
