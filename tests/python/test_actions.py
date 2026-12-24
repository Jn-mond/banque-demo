"""Actions sensibles : dates limites, contenus et deux personnes."""

from itertools import product

import pytest

from pilote import appeler, sen

BONS = {"CAL": {"valeur": "O"}, "PAR": {"objet": "CAL-JOURS-MINI", "valeur": "400"}, "ATT": {"objet": "PGVIRIMP"}}


@pytest.mark.regle("SOC-RG-09", "SOC-RG-11")
def test_dates_limites_de_chaque_action():
    jours = {"20261222": -1, "20261223": 0, "20261224": 1, "20270101": 9}
    for (genre, contenu), (jour, ecart) in product(BONS.items(), jours.items()):
        ajout = "00" if ecart > 0 else "50"
        assert appeler([sen(genre=genre, jour=jour, **contenu)]) == [ajout], (genre, jour)
        assert appeler([sen(genre=genre, jour=jour, ouverte=None, **contenu)]) == ["00"], (genre, jour)
    for jour, ecart in jours.items():
        assert appeler([sen(genre="PAR", sens="X", jour=jour, objet="P")]) == ["00" if ecart > 0 else "50"]
        # On peut mettre fin à un traitement dès la journée ouverte.
        assert appeler([sen(genre="ATT", sens="X", jour=jour, objet="P")]) == ["00" if ecart >= 0 else "50"]


@pytest.mark.regle("SOC-RG-09", "SOC-RG-11")
@pytest.mark.parametrize(("appel", "reponse"), [
    (sen(genre="CAL", sens="X", jour="20261224", valeur="O"), "47"),
    (sen(genre="CAL", sens=" ", jour="20261224", valeur="O"), "47"),
    (sen(genre="CAL", jour="20261224", valeur="X"), "55"), (sen(genre="CAL", jour="20261224"), "55"),
    (sen(genre="CAL", jour="20261224", valeur="O", objet="X"), "48"),
    (sen(genre="PAR", jour="20261224", valeur="4"), "48"), (sen(genre="PAR", jour="20261224", objet="P"), "55"),
    (sen(genre="PAR", sens="X", jour="20261224", objet="P", valeur="4"), "55"),
    (sen(genre="ATT", jour="20261224"), "48"), (sen(genre="ATT", jour="20261224", objet="PGVIRIMP2"), "48"),
    (sen(genre="ATT", jour="20261224", objet="P", valeur="X"), "55"),
    (sen(genre="CAL", jour="20261232", valeur="O"), "49"), (sen(genre="CAL", valeur="O"), "49"),
    (sen(genre="XXX", jour="20261224"), "43"), (sen("?"), "41"),
])
def test_contenus_refuses(appel, reponse):
    assert appeler([appel]) == [reponse]


@pytest.mark.regle("SOC-RG-05")
def test_la_fermeture_ne_s_attend_pas_elle_meme():
    """PGSOCFER se verrait lui-même sans fin : la journée ne fermerait jamais. L'enlever reste permis."""
    cas = [("PGSOCFER", "A", "58"), ("PGSOCFER", "X", "00"), ("PGSOCFE", "A", "00"), ("PGSOCEMI", "A", "00")]
    for ouverte, (objet, sens, reponse) in product(("20261223", None), cas):
        appel = sen(genre="ATT", ouverte=ouverte, jour="20261224", objet=objet, sens=sens)
        assert appeler([appel]) == [reponse], (objet, sens)
    assert appeler([sen(genre="PAR", jour="20261224", objet="PGSOCFER", valeur="1")]) == ["00"]


@pytest.mark.regle("SOC-RG-01", "SOC-RG-02")
@pytest.mark.parametrize(("ouverte", "ouvrable", "sens", "reponse"), [
    (None, "O", "A", "00"), (None, "N", "A", "57"), (None, " ", "A", "57"), ("20261223", "O", "A", "56"),
    (None, "O", "X", "47")])
def test_premiere_ouverture(ouverte, ouvrable, sens, reponse):
    appel = sen(genre="OUV", ouverte=ouverte, jour="20261224", ouvrable=ouvrable, sens=sens)
    assert appeler([appel]) == [reponse]


@pytest.mark.regle("SOC-RG-18")
@pytest.mark.parametrize(("champs", "reponse"), [
    ({}, "00"), ({"etape": "V", "agent": "AGT002", "demandeur": "AGT001"}, "00"),
    ({"etape": "V", "agent": "AGT001", "demandeur": "AGT001"}, "46"), ({"etape": "V", "demandeur": ""}, "44"),
    ({"etape": "X"}, "42"), ({"agent": ""}, "44"), ({"agent": "AGT 01"}, "44"), ({"agent": "agt001"}, "44"),
    ({"cle": ""}, "45"), ({"genre": "ABC"}, "43"), ({"ouverte": "20261232"}, "41"),
])
def test_personnes(champs, reponse):
    assert appeler([sen("A", **champs)]) == [reponse]
