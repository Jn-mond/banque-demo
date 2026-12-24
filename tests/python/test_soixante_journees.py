"""60 journées de suite, sans intervention : fêtes de fin d'année, puis Pâques d'une année bissextile (SOC_DB2=1).

La date à fermer est lue dans le dernier fichier JOURNEE, comme le fera l'exploitation. Le calendrier a
4 000 jours, comme prévu en production. Chaque fichier est comparé à celui que le test calcule.
"""

import time
from datetime import date, timedelta
from itertools import pairwise
from typing import NamedTuple

import pytest

import base as outil
from pilote_journee import banque_jetable, calendrier, fichier_journee
from pilote_programmes import detail, ecrit, jours, ouvre

NB_JOURS = 4000
NB_JOURNEES = 60


class Periode(NamedTuple):
    base: str
    premiere: date
    # Écrits à la main : ils ne dépendent pas du calcul de Pâques du test.
    sauts: tuple[tuple[str, str], ...]


FETES = Periode("SOCFETES", date(2026, 11, 30), (("20261224", "20261228"), ("20261231", "20270104")))
PAQUES = Periode(
    "SOCPAQUE",
    date(2028, 2, 14),
    (("20280228", "20280229"), ("20280229", "20280301"), ("20280413", "20280418"), ("20280428", "20280502")),
)


@pytest.mark.regle("SOC-RG-02", "SOC-RG-03", "SOC-RG-05", "SOC-RG-07", "SOC-RG-17")
@pytest.mark.parametrize("periode", [FETES, PAQUES], ids=["fetes", "paques"])
def test_soixante_journees(tmp_path, periode):
    debut_calendrier = periode.premiere - timedelta(7)
    tous = (debut_calendrier + timedelta(n) for n in range(NB_JOURS))
    ouvrables = [jour for jour in tous if ouvre(jour) == "O"]
    rang = ouvrables.index(periode.premiere)
    attendues = [ecrit(jour) for jour in ouvrables[rang - 1 : rang + NB_JOURNEES + 2]]
    assert set(periode.sauts) <= set(pairwise(attendues)), "la période doit passer par ces jours"

    with banque_jetable(periode.base, tmp_path) as chaine:
        premiere = ecrit(periode.premiere)
        chaine.appliquer("CAL", *jours(debut_calendrier, NB_JOURS))
        chaine.appliquer("PAR", detail("20260101", "400", "CAL-JOURS-MINI"))
        chaine.appliquer("ATT", detail(premiere, objet="PGVIRIMP"))
        chaine.appliquer("OUV", detail(premiere))
        assert chaine.emettre().code == 0
        # Le traitement attendu réussit chaque jour ouvrable de la période, et lui seul.
        chaine.sql(
            "INSERT INTO TBSOCPAS (PAS_NUMERO, PAS_TRAIT, PAS_VERSION, PAS_DATE, PAS_HEURE)"
            " SELECT NEXT VALUE FOR SQSOCPAS, 'PGVIRIMP', '1', CAL_DATE, CURRENT TIMESTAMP FROM TBSOCCAL"
            f" WHERE CAL_OUVRE = 'O' AND CAL_DATE BETWEEN '{periode.premiere}' AND"
            f" '{date.fromisoformat(attendues[NB_JOURNEES])}';\n"
            "INSERT INTO TBSOCFIN (FIN_NUMERO, FIN_HEURE, FIN_CODE, FIN_LUS, FIN_ECRITS)"
            " SELECT PAS_NUMERO, CURRENT TIMESTAMP, 0, 0, 0 FROM TBSOCPAS WHERE PAS_TRAIT = 'PGVIRIMP'"
        )
        durees = []
        for numero in range(1, NB_JOURNEES + 1):
            a_fermer = chaine.fichiers()["JOURNEE"][81:89].decode()
            assert a_fermer == attendues[numero]
            depart = time.monotonic()
            rendu = chaine.fermer(a_fermer)
            durees.append(time.monotonic() - depart)
            veille, ouverte, suivante = attendues[numero : numero + 3]
            attendu = {
                "JOURNEE": fichier_journee(numero + 1, ouverte, veille, suivante),
                "CALENDRIER": calendrier(1, "00010101", debut_calendrier, NB_JOURS),
            }
            assert (rendu.code, chaine.fichiers()) == (0, attendu), (a_fermer, rendu)
        # Délais de la spécification, section 9.
        print(f"{periode.base} : {sum(durees):.0f} s pour {NB_JOURNEES} journées, {max(durees):.1f} s au plus")
        assert max(durees) < 10 and sum(durees) < 300, durees

        # Aucune journée en trop ou en moins, un envoi écrit par journée, aucun passage en échec.
        etat = chaine.etat()
        iso = [date.fromisoformat(jour).isoformat() for jour in attendues]
        assert [e for e in etat if e.startswith("JOU ")] == [f"JOU {a} {b}" for a, b in pairwise(iso[1:-1])]
        assert f"COU {iso[NB_JOURNEES + 1]}" in etat
        assert sum(e.startswith("ENV JOURNEE") for e in etat) == NB_JOURNEES + 1
        assert sum(e.startswith("ECR JOURNEE") for e in etat) == NB_JOURNEES + 1
        en_echec = (
            "SELECT PAS_TRAIT FROM SOC.TBSOCPAS LEFT JOIN SOC.TBSOCFIN ON FIN_NUMERO = PAS_NUMERO"
            " WHERE FIN_CODE IS NULL OR FIN_CODE <> 0"
        )
        assert outil.lignes(periode.base, en_echec) == []

        # Fichiers perdus : relancer la dernière fermeture les réécrit à l'identique (section 8).
        for nom in attendu:
            (chaine.sortie / nom).unlink()
        assert (chaine.fermer(a_fermer).code, chaine.fichiers()) == (0, attendu)
        assert chaine.etat() == etat
