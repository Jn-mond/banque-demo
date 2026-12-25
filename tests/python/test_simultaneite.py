"""Fermeture et action sensible en même temps, verrou trop long, connexion coupée, autre version (SOC_DB2=1).

Les tests se suivent, à partir du 23/12/2026. Un verrou est attendu 8 secondes.
"""

import re
import time
from datetime import date

import pytest

import base as outil
from pilote_journee import banque_jetable, calendrier, fichier_journee
from pilote_programmes import action, detail, jours

BASE = "SOCSIMUL"
PREMIER, NB_JOURS = date(2026, 12, 21), 500


@pytest.fixture(scope="module")
def chaine(tmp_path_factory):
    with banque_jetable(BASE, tmp_path_factory.mktemp("simul"), pannes=("PGSOCACT", "PGSOCFER")) as chaine:
        chaine.appliquer("CAL", *jours(PREMIER, NB_JOURS))
        chaine.appliquer("PAR", detail("20260101", "400", "CAL-JOURS-MINI"))
        chaine.appliquer("OUV", detail("20261223"))
        assert chaine.emettre().code == 0
        yield chaine


def en_pause(lancement) -> bool:
    """Laisse au programme le temps d'arriver à sa pause, et vérifie qu'il y est."""
    time.sleep(1.5)
    return lancement.processus.poll() is None


def rang_du_verrou(compte) -> int:
    """Numéro de l'appel qui verrouille la journée : le premier V valide le début, le suivant verrouille."""
    return [ligne.split()[1:] for ligne in compte.lignes if re.fullmatch(r"APPEL \d{5} V", ligne)][1][0]


@pytest.mark.regle("SOC-RG-09", "SOC-RG-01")
def test_une_action_attend_la_fermeture(chaine):
    """Le 24/12 s'ouvre pendant que l'on valide sa fermeture exceptionnelle : il est trop tard, refus."""
    demande = chaine.demander("CAL", detail("20261224", "N"))
    fermeture = chaine.fermeture("20261223", "P00006")
    assert en_pause(fermeture)
    refus = chaine.valider("CAL", demande.reference, panne="N00000")
    ferme = fermeture.compte()
    assert ferme.code == 0, ferme
    assert (refus.code, refus.motif) == (12, "50"), refus
    chaine.verrou, chaine.derniere_validation = int(rang_du_verrou(refus)), ferme.appels - 1
    etat = chaine.etat()
    assert "COU 2026-12-24" in etat and not any(e.startswith("ENV CALENDRIERSOC2") for e in etat)
    assert chaine.emettre().code == 0
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(2, "20261224", "20261223", "20261228")


def valider_en_pause(chaine, reference):
    """Une validation arrêtée juste après avoir verrouillé la journée."""
    envoi = chaine.fichier(action("V", genre="CAL", agent="AGT002", cle=chaine.cle(), ref=reference))
    chaine.numeros["VIR"] += 1
    validation = chaine.lancer(envoi, f"P{chaine.verrou + 1:05}")
    assert en_pause(validation)
    return validation


@pytest.mark.regle("SOC-RG-02", "SOC-RG-17")
def test_une_fermeture_attend_l_action(chaine):
    """Le 29/12 devient fermé pendant la fermeture du 24/12 : le jour suivant annoncé en tient compte."""
    demande = chaine.demander("CAL", detail("20261229", "N"))
    validation = valider_en_pause(chaine, demande.reference)
    rendu = chaine.fermer("20261224")
    assert validation.compte().code == 4
    assert rendu.code == 0, rendu
    assert chaine.fichiers() == {
        "JOURNEE": fichier_journee(3, "20261228", "20261224", "20261230"),
        "CALENDRIER": calendrier(2, "20261224", PREMIER, NB_JOURS, ("20261229",)),
    }


@pytest.mark.regle("SOC-RG-17", "SOC-RG-02")
def test_l_action_change_le_jour_suivant_pendant_la_fermeture(chaine):
    """L'action réserve un nouvel envoi JOURNEE. La fermeture, qui attendait, refuse tant qu'il n'est pas écrit."""
    demande = chaine.demander("CAL", detail("20261230", "N"))
    validation = valider_en_pause(chaine, demande.reference)
    refus = chaine.fermeture("20261228").compte()
    assert validation.compte().code == 4
    assert (refus.code, refus.motif) == (12, "97"), refus
    assert chaine.emettre().code == 0
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(4, "20261228", "20261224", "20261231")
    assert chaine.fermer("20261228").code == 0
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(5, "20261231", "20261228", "20270104")


@pytest.mark.regle("SOC-RG-03", "SOC-RG-04", "SOC-RG-19")
def test_verrou_trop_long(chaine):
    """La seconde fermeture ne peut pas attendre assez : code 12, fin écrite. La relancer suffit."""
    premiere = chaine.fermeture("20261231", "L00006")
    assert en_pause(premiere)
    depart = time.monotonic()
    seconde = chaine.fermeture("20261231").compte()
    duree = time.monotonic() - depart
    assert seconde.code == 12 and any("SQLCODE" in ligne and "911" in ligne for ligne in seconde.lignes), seconde
    assert 7 < duree < 12, duree
    assert premiere.compte().code == 0
    assert "COU 2027-01-04" in chaine.etat()
    assert chaine.fermer("20261231").code == 0
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(6, "20270104", "20261231", "20270105")


@pytest.mark.regle("SOC-RG-04", "SOC-RG-19")
def test_connexion_coupee_par_db2(chaine):
    """Db2 coupe la connexion juste avant la validation finale : rien n'a changé, le passage reste sans fin."""
    avant = chaine.etat()
    fermeture = chaine.fermeture("20270104", f"L{chaine.derniere_validation:05}")
    assert en_pause(fermeture)
    _, liste = outil.db2(f"LIST APPLICATIONS FOR DATABASE {BASE};\n")
    # Seule la connexion de ce programme, dans cette base jetable, est coupée.
    numeros = [ligne.split()[2] for ligne in liste.splitlines() if "PGSOCFER" in ligne and BASE in ligne]
    assert len(numeros) == 1, liste
    code, sortie = outil.db2(f"FORCE APPLICATION ({int(numeros[0])});\n")
    assert code == 0, sortie
    coupee = fermeture.compte()
    assert coupee.code == 12 and any("SANS FIN" in ligne for ligne in coupee.lignes), coupee
    assert chaine.etat() == avant
    assert chaine.fermer("20270104").code == 0
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(7, "20270105", "20270104", "20270106")


@pytest.mark.regle("SOC-RG-19")
@pytest.mark.parametrize("ecart", [-1, 1], ids=["ancienne", "recente"])
def test_autre_version_de_la_base(chaine, ecart):
    """Une base plus ancienne ou plus récente que les programmes : code 12 dès le démarrage, sans aucune trace."""
    passages = "SELECT CHAR(COUNT(*)) FROM SOC.TBSOCPAS"
    avant, nombre = chaine.etat(), outil.lignes(BASE, passages)
    # La version est le plus grand numéro : le dernier, mis à zéro, laisse l'avant-dernier.
    derniere = len(outil.scripts())
    numero = 0 if ecart < 0 else derniere + 1
    chaine.sql(f"UPDATE TBSOCVER SET VER_NUMERO = {numero} WHERE VER_NUMERO = {derniere}")
    try:
        comptes = [
            chaine.lancer(chaine.fichier(action(), detail("20270201", "400", "CAL-JOURS-MINI"))).compte(),
            chaine.fermeture("20270105").compte(),
            chaine.emission().compte(),
        ]
    finally:
        chaine.sql(f"UPDATE TBSOCVER SET VER_NUMERO = {derniere} WHERE VER_NUMERO = {numero}")
    assert [compte.code for compte in comptes] == [12] * 3, comptes
    assert all(any("CONNEXION REFUSEE" in ligne for ligne in compte.lignes) for compte in comptes), comptes
    assert (chaine.etat(), outil.lignes(BASE, passages)) == (avant, nombre)
