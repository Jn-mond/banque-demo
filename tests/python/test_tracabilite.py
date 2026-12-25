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


def test_les_regles_de_chaque_perimetre_sont_lues():
    python = ('@pytest.mark.regle("REF-RG-01")\n    Cas("a", "REF-RG-02", FAIT, ()),\n'
              '    Cas("b", "XYZ-RG-03", FAIT, ()),\n')
    assert tracabilite.regles_python(python) == {"REF-RG-01", "REF-RG-02"}
    assert tracabilite.regles_gherkin("  @REF-RG-04 @SOC-RG-05\n  Scenario: a\n") == {"REF-RG-04", "SOC-RG-05"}
    assert tracabilite.scenarios_sans_regle("Feature: f\n  @REF-RG-04\n  Scenario: suivi\n    Given a\n") == []
    cobol = "           05 FILLER PIC X(40) VALUE\n              'REF-RG-07 suivi'.\n"
    assert tracabilite.cas_cobol_sans_regle(cobol) == []


def test_scenario_sans_regle_est_vu():
    texte = ("Feature: f\n  Scenario: nu\n    Given a\n"
             "  @SOC-RG-07\n  Scenario: suivi\n    Given a\n")
    assert tracabilite.scenarios_sans_regle(texte) == ["nu"]


def test_cas_cobol_sans_regle_est_vu():
    texte = ("           05 FILLER PIC X(40) VALUE\n              'SOC-RG-07 suivi'.\n"
             "           05 FILLER PIC X(40) VALUE\n              'nu'.\n")
    assert tracabilite.cas_cobol_sans_regle(texte) == ["nu"]
    assert tracabilite.cas_cobol_sans_regle("") == ["aucun cas trouvé"]


def test_les_regles_des_tests_python_sont_lues():
    source = ('@pytest.mark.regle("SOC-RG-01", "SOC-RG-02")\n    Cas("a", "SOC-RG-03", FAIT, ()),\n'
              '    *(Cas(f"b {t}", "SOC-RG-04", FAIT, ()) for t in T),\n# "SOC-RG-05"\n')
    assert tracabilite.regles_python(source) == {"SOC-RG-01", "SOC-RG-02", "SOC-RG-03", "SOC-RG-04"}
