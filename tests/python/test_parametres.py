"""Valeurs de paramètres comparées à une lecture indépendante."""

import random
import re
from datetime import datetime
from decimal import Decimal

import pytest

from pilote import appeler, typ

FORMES = {"N": r"0|-?[1-9]\d{0,12}", "M": r"(0|-?[1-9]\d{0,12})\.\d\d|-0\.(?!00)\d\d", "D": r"\d{8}"}


def lire(genre: str, texte: str) -> Decimal | None:
    if not re.fullmatch(FORMES[genre], texte, re.ASCII):
        return None
    if genre == "D":
        try:
            if datetime.strptime(texte, "%Y%m%d").year < 1601:
                return None
        except ValueError:
            return None
    return Decimal(texte)


def attendu(genre: str, valeur: str, mini: str, maxi: str) -> str:
    bas, haut, lu = lire(genre, mini), lire(genre, maxi), lire(genre, valeur)
    if bas is None or haut is None or bas > haut:
        return "72"
    if lu is None:
        return "73"
    return "74" if lu < bas else "75" if lu > haut else "00"


@pytest.mark.regle("SOC-RG-12")
def test_trente_mille_valeurs():
    tirage, cas = random.Random(12), []
    bornes = {"N": ("-500", "999"), "M": ("-10.00", "1500.50"), "D": ("20260101", "20271231")}
    justes = {"N": lambda: str(tirage.randint(-600, 1100)),
              "M": lambda: str(Decimal(tirage.randint(-1100, 151000)).scaleb(-2)),
              "D": lambda: f"{tirage.randint(2025, 2028)}{tirage.randint(0, 13):02}{tirage.randint(0, 32):02}"}
    for _ in range(30_000):
        genre = tirage.choice("NMD")
        valeur = justes[genre]()
        if tirage.random() < 0.5:  # abîmer un caractère, en ajouter ou en ôter un
            rang = tirage.randrange(len(valeur) + 1)
            valeur = valeur[:rang] + tirage.choice(("", *"0123456789-+., AE")) + valeur[rang + tirage.randint(0, 1):]
        cas.append((genre, valeur.rstrip(" "), *bornes[genre]))
    obtenus = appeler([typ(*c) for c in cas])
    ecarts = [(c, o, attendu(*c)) for c, o in zip(cas, obtenus, strict=True) if o != attendu(*c)]
    assert ecarts == []


@pytest.mark.regle("SOC-RG-12")
@pytest.mark.parametrize("genre", "NMD")
def test_une_definition_fausse_refuse_tout(genre):
    bon, plus = {"N": ("1", "9"), "M": ("1.00", "9.00"), "D": ("20260101", "20271231")}[genre]
    cas = [(bon, "", plus), (bon, bon, ""), (bon, plus, bon), (bon, "x", plus), (bon, bon, plus)]
    assert appeler([typ(genre, *c) for c in cas]) == ["72", "72", "72", "72", "00"]


@pytest.mark.regle("SOC-RG-12")
def test_treize_chiffres_au_plus():
    bornes = ("-9999999999999", "9999999999999")
    valeurs = {"9999999999999": "00", "-9999999999999": "00", "10000000000000": "73", "-10000000000000": "73"}
    assert appeler([typ("N", valeur, *bornes) for valeur in valeurs]) == list(valeurs.values())
    montants = {"9999999999999.99": "00", "10000000000000.00": "73"}
    assert appeler([typ("M", v, "0.00", "9999999999999.99") for v in montants]) == list(montants.values())


@pytest.mark.regle("SOC-RG-12")
def test_texte_de_la_liste():
    cas = [("SHA", "O", "00"), ("SHA", "N", "76"), ("SHA", " ", "76"), ("", "O", "73"), (" SHA", "O", "73")]
    assert appeler([typ("T", valeur, presence=presence) for valeur, presence, _ in cas]) == [rc for *_, rc in cas]


@pytest.mark.regle("SOC-RG-12")
def test_type_inconnu():
    assert appeler([typ("X", "1", "1", "9"), typ(" ", "1", "1", "9")]) == ["71", "71"]
