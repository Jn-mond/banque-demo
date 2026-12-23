"""Fermeture : toutes les combinaisons, comparées à la règle écrite une seconde fois."""

from datetime import date, timedelta
from itertools import product

import pytest

from pilote import appeler, clo


@pytest.mark.regle("SOC-RG-01", "SOC-RG-03")
def test_situer_la_demande():
    dates = ("20261222", "20261223", "20261224", "20261232", "")
    cas = list(product(dates, ("20261223", None), (True, False)))
    attendues = []
    for demandee, ouverte, fermee in cas:
        if demandee in ("20261232", ""):
            attendues.append("93 12")
        elif demandee == ouverte:
            attendues.append("00 00")
        elif fermee:
            attendues.append("91 00")
        else:
            attendues.append("95 12" if ouverte else "94 12")
    assert appeler([clo("S", d, o, f) for d, o, f in cas]) == attendues


@pytest.mark.regle("SOC-RG-02", "SOC-RG-05", "SOC-RG-08", "SOC-RG-17")
def test_conclure():
    suivante = date(2026, 12, 24)
    cas = list(product((0, 1, 7), (True, False), (True, False), (366, 399, 400, 401, 3650), (366, 400)))
    lignes, attendues = [], []
    for manquants, ecrit, connue, reste, mini in cas:
        fin = f"{suivante + timedelta(days=reste):%Y%m%d}"
        lignes.append(clo("C", manquants=manquants, ecrit=ecrit, suivante="20261224" if connue else "", fin=fin,
                          mini=mini))
        attendues.append("96 12" if manquants else "97 12" if not ecrit else "98 12" if not connue
                         else "92 04" if reste < mini else "00 00")
    assert appeler(lignes) == attendues


@pytest.mark.regle("SOC-RG-02")
@pytest.mark.parametrize("champs", [
    {"suivante": "20261223"}, {"suivante": "20261222"}, {"suivante": "20261232"}, {"fin": ""}, {"fin": "20261223"},
    {"mini": 0}, {"demandee": "20261222"}, {"ouverte": None}])
def test_conclure_sur_des_donnees_incoherentes(champs):
    assert appeler([clo("C", **champs)]) == ["90 12"]


@pytest.mark.regle("SOC-RG-03")
def test_fonction_inconnue():
    assert appeler([clo("?")]) == ["90 12"]
