"""Sommes et arrondis comparés au calcul décimal exact de Python."""

import random
from decimal import ROUND_HALF_UP, Decimal

import pytest

from pilote import appeler, mnt, montant_lu

MAXI = Decimal("9999999999999.99")
CENTIME = Decimal("0.01")


def au_hasard(tirage: random.Random, decimales: int) -> Decimal:
    chiffres = tirage.randrange(10 ** tirage.randint(1, 13 + decimales))
    return Decimal(tirage.choice((-1, 1)) * chiffres).scaleb(-decimales)


def reponse(exact: Decimal) -> tuple[str, Decimal]:
    return ("00", exact) if abs(exact) <= MAXI else ("31", Decimal(0))


@pytest.mark.regle("SOC-RG-21")
def test_vingt_mille_sommes():
    tirage = random.Random(21)
    paires = [(au_hasard(tirage, 2), au_hasard(tirage, 2)) for _ in range(20_000)]
    paires += [(x, y) for x in (MAXI, -MAXI, MAXI - CENTIME) for y in (CENTIME, -CENTIME, MAXI, -MAXI)]
    obtenues = [montant_lu(r) for r in appeler([mnt("A", a, b) for a, b in paires])]
    assert obtenues == [reponse(a + b) for a, b in paires]


@pytest.mark.regle("SOC-RG-22")
def test_vingt_mille_arrondis():
    tirage = random.Random(22)
    calculs = [au_hasard(tirage, 10) for _ in range(15_000)]
    # Autour d'un demi-centime exact, là où un arrondi se trompe.
    for _ in range(5_000):
        demi = au_hasard(tirage, 2) + Decimal("0.005")
        calculs.append(demi + tirage.choice((-1, 0, 1)) * Decimal("0.0000000001"))
    calculs = [c for c in calculs if abs(c) < 10**13]
    obtenus = [montant_lu(r) for r in appeler([mnt("R", calcul=c) for c in calculs])]
    assert obtenus == [reponse(c.quantize(CENTIME, ROUND_HALF_UP)) for c in calculs]
