"""Les réponses COBOL comparées à un calcul indépendant.

Le COBOL calcule Pâques par la méthode de Meeus. Ici, Pâques est cherché par
sa définition : le dimanche qui suit la pleine lune ecclésiastique du 21 mars
ou d'après, donnée par l'épacte grégorienne.
"""

from datetime import date, timedelta

import pytest

ORIGINE = date(1600, 12, 31).toordinal()
ANNEES = (1600, 1601, 1900, 2000, 2027, 2028, 2100, 9999)


def paques(annee: int) -> date:
    siecle = annee // 100 + 1
    nombre_d_or = annee % 19 + 1
    epacte = (11 * nombre_d_or + 20 + (8 * siecle + 5) // 25 - 5 - (3 * siecle // 4 - 12)) % 30
    if epacte == 24 or (epacte == 25 and nombre_d_or > 11):
        epacte += 1
    pleine_lune = date(annee, 3, 1) + timedelta(days=(44 - epacte if epacte <= 23 else 74 - epacte) - 1)
    return pleine_lune + timedelta(days=7 - (pleine_lune.weekday() + 1) % 7)


def t2_ouvert(jour: date) -> bool:
    ecart = (jour - paques(jour.year)).days
    fixe = (jour.month, jour.day) in {(1, 1), (5, 1), (12, 25), (12, 26)}
    return jour.weekday() < 5 and ecart not in (-2, 1) and not fixe


def reponse_attendue(annee: int, mmjj: int) -> tuple[str, int]:
    mois, jour = divmod(mmjj, 100)
    if annee < 1601:
        return "52", 0
    if not 1 <= mois <= 12:
        return "53", 0
    try:
        return "00", date(annee, mois, jour).toordinal() - ORIGINE
    except ValueError:
        return "54", 0


@pytest.mark.technique("Vérifie le calcul de référence lui-même")
@pytest.mark.parametrize("attendu", [date(2008, 3, 23), date(2026, 4, 5), date(2027, 3, 28), date(2028, 4, 16),
                                     date(2038, 4, 25), date(2049, 4, 18), date(2076, 4, 19)])
def test_paques_connus(attendu):
    assert paques(attendu.year) == attendu


@pytest.mark.regle("SOC-RG-07")
def test_toute_date_de_huit_annees(lignes_du_pilote):
    attendues = [[f"{annee:04}{mmjj:04}", rc, f"{jour:09}"] for annee in ANNEES for mmjj in range(10_000)
                 for rc, jour in [reponse_attendue(annee, mmjj)]]
    assert lignes_du_pilote["D"] == attendues


@pytest.mark.regle("SOC-RG-07")
def test_fermetures_de_t2_de_2001_a_2100(lignes_du_pilote):
    attendues, jour = [], date(2001, 1, 1)
    while jour.year <= 2100:
        attendues.append([f"{jour:%Y%m%d}", "00", "O" if t2_ouvert(jour) else "N"])
        jour += timedelta(days=1)
    assert lignes_du_pilote["F"] == attendues
