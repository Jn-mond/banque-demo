"""PGSOCACT, action sensible, lancé pour de vrai sur une base Db2 neuve (SOC_DB2=1).

Les tests se suivent, comme dans la banque : installation, première ouverture au 23/12/2026, puis
actions de la journée ouverte. Rien ne s'efface : chaque test prend ses propres clés, et un émetteur
à lui quand il compte les envois. Un refus est prouvé par l'état de la base, identique avant et après.
"""

import itertools
import os
import time
from datetime import date, timedelta

import pytest

import acces
import base as outil
from pilote_programmes import (
    Compte,
    Lancement,
    action,
    construire_avec_pannes,
    detail,
    entete,
    fin,
    octets,
)

BASE = "SOCACTIO"
PROGRAMME = acces.RACINE / "src/batch/PGSOCACT.cbl"
OUVERTE, DEMAIN = "20261223", "20261224"
PREMIER, NB_JOURS = date(2026, 12, 21), 4000
# Le contenu des tables, sans les traces de passage : un refus ne doit rien y changer.
ETAT = """
SELECT 'ACT ' CONCAT ACT_REF CONCAT ACT_TYPE CONCAT ACT_AGENT CONCAT ACT_CLE FROM SOC.TBSOCACT
UNION ALL SELECT 'DET ' CONCAT DET_REF CONCAT DIGITS(DET_LIGNE) CONCAT DET_SENS CONCAT DET_OBJET
  CONCAT CHAR(DET_DATE, ISO) CONCAT DET_VALEUR FROM SOC.TBSOCDET WHERE DET_LIGNE < 20
UNION ALL SELECT 'DET ' CONCAT DET_REF CONCAT CHAR(COUNT(*)) FROM SOC.TBSOCDET GROUP BY DET_REF
UNION ALL SELECT 'DEC ' CONCAT DEC_REF CONCAT DEC_DEMANDEUR CONCAT DEC_VALIDEUR CONCAT DEC_CLE FROM SOC.TBSOCDEC
UNION ALL SELECT 'VAL ' CONCAT VAL_CODE CONCAT CHAR(VAL_EFFET, ISO) CONCAT VAL_VALEUR FROM SOC.TBSOCVAL
UNION ALL SELECT 'ATT ' CONCAT ATT_TRAIT CONCAT CHAR(ATT_DEBUT, ISO) CONCAT COALESCE(CHAR(ATT_FIN, ISO), '')
  FROM SOC.TBSOCATT
UNION ALL SELECT 'CAL ' CONCAT CAL_OUVRE CONCAT CHAR(COUNT(*)) CONCAT CHAR(MIN(CAL_DATE), ISO)
  CONCAT CHAR(MAX(CAL_DATE), ISO) CONCAT CHAR(SUM(BIGINT(DAYS(CAL_DATE)))) FROM SOC.TBSOCCAL GROUP BY CAL_OUVRE
UNION ALL SELECT 'COU ' CONCAT CHAR(COU_DATE, ISO) FROM SOC.TBSOCCOU
UNION ALL SELECT 'CPT ' CONCAT CHAR(CPT_DATE, ISO) CONCAT CHAR(CPT_DERNIER) FROM SOC.TBSOCCPT
UNION ALL SELECT 'ENV ' CONCAT ENV_CONTRAT CONCAT ENV_EMETTEUR CONCAT CHAR(ENV_NUMERO) CONCAT CHAR(ENV_DATE, ISO)
  FROM SOC.TBSOCENV
"""
# Le dernier passage : date, code, enregistrements lus, lignes écrites.
DERNIERE_FIN = """
SELECT COALESCE(CHAR(PAS_DATE, ISO), '-') CONCAT ' ' CONCAT RTRIM(CHAR(FIN_CODE)) CONCAT ' ' CONCAT RTRIM(CHAR(FIN_LUS))
  CONCAT ' ' CONCAT RTRIM(CHAR(FIN_ECRITS)) FROM SOC.TBSOCPAS JOIN SOC.TBSOCFIN ON FIN_NUMERO = PAS_NUMERO
  WHERE PAS_NUMERO = (SELECT MAX(PAS_NUMERO) FROM SOC.TBSOCPAS)
"""


def paques(annee: int) -> date:
    """Calcul de Gauss : une autre méthode que celle de SPSOCFET."""
    a, b, c = annee % 19, annee % 4, annee % 7
    k = annee // 100
    m = (15 - (13 + 8 * k) // 25 + k - k // 4) % 30
    n = (4 + k - k // 4) % 7
    d = (19 * a + m) % 30
    e = (2 * b + 4 * c + 6 * d + n) % 7
    jour = date(annee, 3, 22) + timedelta(d + e)
    if (d, e) == (29, 6) or ((d, e) == (28, 6) and (11 * m + 11) % 30 < 19):
        jour -= timedelta(7)
    return jour


def ouvre(jour: date) -> str:
    ferme = jour.weekday() > 4 or (jour.month, jour.day) in ((1, 1), (5, 1), (12, 25), (12, 26))
    return "N" if ferme or (jour - paques(jour.year)).days in (-2, 1) else "O"


def ecrit(jour: date) -> str:
    return jour.strftime("%Y%m%d")


def jours(debut: date, nombre: int) -> list[str]:
    return [detail(ecrit(j), ouvre(j)) for j in (debut + timedelta(n) for n in range(nombre))]


def sql(ordres: str) -> None:
    outil.executer(BASE, f"SET CURRENT SCHEMA = 'SOC';\n{ordres};\nCOMMIT;")


def etat() -> list[str]:
    return [ligne.rstrip() for ligne in outil.lignes(BASE, ETAT)]


class Banque:
    """Lance le programme, et tient le numéro d'envoi de chaque émetteur : un envoi refusé reste attendu."""

    def __init__(self, dossier):
        self.dossier, self.numeros, self.cles = dossier, {}, itertools.count(1)
        self.executable = self.a_pannes = None

    def lancer(self, contenu: bytes | None, panne: str = "", base: str = BASE, **fichiers) -> Lancement:
        executable = self.a_pannes if panne else self.executable
        return Lancement(executable, base, self.dossier, panne, SOCDEM=contenu, **fichiers)

    def fichier(self, *corps: str, emetteur="VIR", **champs) -> bytes:
        numero = self.numeros.get(emetteur, 0) + 1
        return octets(entete(**{"numero": numero, "emetteur": emetteur, **champs}), *corps, fin(len(corps)))

    def envoyer(self, *corps: str, emetteur="VIR", **champs) -> Compte:
        compte = self.lancer(self.fichier(*corps, emetteur=emetteur, **champs)).compte()
        if compte.code in (0, 4):
            self.numeros[emetteur] = self.numeros.get(emetteur, 0) + 1
        return compte

    def cle(self) -> str:
        return f"C{next(self.cles)}"

    def demander(self, genre: str, *details: str, **champs) -> Compte:
        return self.envoyer(action(genre=genre, **{"cle": self.cle(), **champs}), *details)

    def valider(self, genre: str, reference: str, **champs) -> Compte:
        champs = {"agent": "AGT002", "cle": self.cle(), **champs}
        return self.envoyer(action("V", genre=genre, ref=reference, **champs))

    def appliquer(self, genre: str, *details: str) -> None:
        """Demande et validation, sans refus."""
        demande = self.demander(genre, *details)
        assert demande.code in (0, 4), demande
        validation = self.valider(genre, demande.reference)
        assert validation.code in (0, 4), validation


@pytest.fixture(scope="module")
def banque(tmp_path_factory):
    if os.environ.get("SOC_DB2") != "1":
        pytest.skip("Db2 non demandé (SOC_DB2=1)")
    outil.creer(BASE)
    try:
        outil.db2(f"UPDATE DB CFG FOR {BASE} USING LOCKTIMEOUT 8;\nACTIVATE DATABASE {BASE};\n")
        outil.installer(BASE)
        dossier = tmp_path_factory.mktemp("actions")
        banque = Banque(dossier)
        modules = [dossier / f"{module}.cbl" for module in acces.precompiler(BASE, dossier)]
        banque.executable = acces.compiler(PROGRAMME, modules, dossier)
        banque.a_pannes = construire_avec_pannes(PROGRAMME, modules, dossier / "pannes")
        yield banque
    finally:
        code, sortie = outil.db2(f"DEACTIVATE DATABASE {BASE};\nDROP DATABASE {BASE};\n", "-s")
        assert code == 0, sortie


def ecrire_les_envois() -> None:
    """Fait la part de PGSOCEMI : noter que les envois du socle sont écrits."""
    sql(
        "INSERT INTO TBSOCECR (ECR_CONTRAT, ECR_NUMERO, ECR_PASSAGE)"
        " SELECT ENV_CONTRAT, ENV_NUMERO, ENV_PASSAGE FROM TBSOCENV WHERE ENV_EMETTEUR = 'SOC' AND NOT EXISTS"
        " (SELECT 1 FROM TBSOCECR WHERE ECR_CONTRAT = ENV_CONTRAT AND ECR_NUMERO = ENV_NUMERO)"
    )


def panne_partout(banque, contenu: bytes) -> None:
    """Le programme échoue à chaque appel de la base, l'un après l'autre : code 12, et rien n'a changé."""
    avant = etat()
    nombre = 0
    for numero in itertools.count(1):
        compte = banque.lancer(contenu, f"E{numero:05}").compte()
        if compte.appels < numero:
            break
        nombre += 1
        # Seule la déconnexion, une fois tout validé, peut échouer sans rien changer au résultat.
        if compte.code != 12:
            assert compte.appels == numero, (numero, compte)
            return
        # Les fonctions V : verrou de la journée, validation de l'action, et surtout validation finale.
        if numero > 2 and f"APPEL {numero:05} V" in compte.lignes:
            assert etat() == avant, numero
    raise AssertionError(f"la fin normale n'a jamais été atteinte en {nombre} appels")


# --- Fichier et connexion


@pytest.mark.regle("SOC-RG-15", "SOC-RG-19")
def test_fichier_absent_ou_vide(banque):
    assert [banque.lancer(c).compte()[0:1] + (banque.lancer(c).compte().motif,) for c in (None, b"")] == [
        (12, "17"),
        (12, "81"),
    ]
    assert (
        outil.lignes(
            BASE,
            "SELECT PAS_TRAIT CONCAT RTRIM(PAS_VERSION) CONCAT COALESCE(CHAR(PAS_DATE), '-')"
            " CONCAT RTRIM(CHAR(FIN_CODE))"
            " CONCAT ' ' CONCAT REJ_MOTIF FROM SOC.TBSOCPAS JOIN SOC.TBSOCFIN ON FIN_NUMERO = PAS_NUMERO"
            " JOIN SOC.TBSOCREJ ON REJ_PASSAGE = PAS_NUMERO",
        )
        == ["PGSOCACT00.01.00-12 17"] * 2 + ["PGSOCACT00.01.00-12 81"] * 2
    )


@pytest.mark.regle("SOC-RG-19")
def test_base_inaccessible(banque):
    """Code 12, et aucun travail : base absente, base non nommée, fichier de connexion absent ou vide."""
    bon = banque.fichier(action(), detail(DEMAIN, "400", "CAL-JOURS-MINI"))
    for base, fichiers in (("SOCNEANT", {}), ("", {}), (BASE, {"SOCCNX": None}), (BASE, {"SOCCNX": b""})):
        compte = banque.lancer(bon, base=base, **fichiers).compte()
        assert (compte.code, compte.reference) == (12, ""), compte
    assert etat() == []


@pytest.mark.regle("SOC-RG-15", "SOC-RG-16", "SOC-RG-17")
def test_fichiers_refuses(banque):
    ligne = detail(DEMAIN, "400", "CAL-JOURS-MINI")
    bon = [entete(), action(), ligne, fin(2)]

    def avec(numero, remplacant):
        return octets(*[remplacant if n == numero else x for n, x in enumerate(bon)])

    entier = octets(*bon)
    cas = [
        (octets(*bon[:3]), 12, "86"),
        (octets(*bon[1:]), 12, "81"),
        (avec(3, fin(3)), 16, "88"),
        (avec(3, fin(2, "+" + "0" * 16 + "1")), 16, "89"),
        (avec(0, entete(contrat="JOURNEE")), 12, "83"),
        (avec(0, entete(version="02.00")), 12, "84"),
        (avec(0, entete(numero=2)), 12, "22"),
        (avec(0, entete(numero=0)), 12, "82"),
        (avec(2, "3" + ligne[1:]), 12, "19"),
        (avec(2, "X" + ligne[1:]), 12, "85"),
        (avec(2, action(cle="A2")), 12, "19"),
        (octets(bon[0], bon[2], bon[1], bon[3]), 12, "19"),
        (octets(bon[0], fin(0)), 12, "18"),
        (octets(bon[0], bon[1], fin(1)), 12, "20"),
        (octets(bon[0], action("V", ref="SOC000101010000000001"), ligne, fin(2)), 12, "20"),
        (octets(bon[0], action("V"), fin(1)), 12, "21"),
        (avec(1, action(ref="SOC000101010000000001")), 12, "21"),
        (entier + b"X", 12, None),
        (entier + octets(ligne), 12, "78"),
        (entier + entier, 12, "78"),
        (b"\n".join(octets(x) for x in bon) + b"\n", 12, None),
        *((entier[:n], 12, None) for n in (1, 36, 119, 121, 200, 239, 241, 300, 359, 361, 370, 387)),
    ]
    for contenu, code, motif in cas:
        compte = banque.lancer(contenu).compte()
        assert compte.code == code and motif in (None, compte.motif), (contenu, compte)
        assert compte.reference == ""
    assert etat() == []


# --- Installation : calendrier, paramètre, traitements attendus, ouverture


@pytest.mark.regle("SOC-RG-02", "SOC-RG-01")
def test_ouvrir_sans_calendrier(banque):
    compte = banque.demander("OUV", detail(OUVERTE))
    assert (compte.code, compte.motif, etat()) == (12, "57", [])


@pytest.mark.regle("SOC-RG-07", "SOC-RG-18", "SOC-RG-13")
def test_charger_le_calendrier(banque):
    """4 000 jours, en moins de 10 secondes à la demande comme à la validation. Aucun jour ne manque."""
    tous = jours(PREMIER, NB_JOURS)
    troue = banque.demander("CAL", *tous[:96], *tous[97:])
    assert (troue.code, troue.motif) == (12, "27")
    assert any(ecrit(PREMIER + timedelta(95)) in ligne for ligne in troue.lignes), troue
    double = banque.demander("CAL", *tous[:50], tous[10])
    assert (double.code, double.motif, etat()) == (12, "26", [])
    depart = time.monotonic()
    demande = banque.envoyer(action(genre="CAL", cle="INSTALLATION"), *tous, date="00010101")
    milieu = time.monotonic()
    assert (demande.code, demande.reference) == (0, "SOC000101010000000001"), demande
    assert outil.lignes(BASE, "SELECT CHAR(CAL_DATE, ISO) FROM SOC.TBSOCCAL") == [], "rien avant la validation"
    # Juste tant que le calendrier est vide : elle laisserait un trou une fois la première appliquée.
    banque.eloignee = banque.demander("CAL", *jours(date(2040, 1, 1), 2)).reference
    milieu_bis = time.monotonic()
    validation = banque.valider("CAL", demande.reference)
    duree = time.monotonic()
    assert (validation.code, validation.reference) == (0, demande.reference), validation
    assert max(milieu - depart, duree - milieu_bis) < 10, (milieu - depart, duree - milieu_bis)
    attendus = [f"{PREMIER + timedelta(n)}{ouvre(PREMIER + timedelta(n))}" for n in range(NB_JOURS)]
    assert outil.lignes(BASE, "SELECT CHAR(CAL_DATE, ISO) CONCAT CAL_OUVRE FROM SOC.TBSOCCAL") == attendus


@pytest.mark.regle("SOC-RG-17")
def test_un_nouvel_envoi_attend_que_le_precedent_soit_ecrit(banque):
    """C-13. La demande passe : elle n'émet rien. La validation attend, et la demande reste à valider."""
    assert any(ligne.startswith("ENV CALENDRIERSOC1") for ligne in etat())
    suite = PREMIER + timedelta(NB_JOURS)
    demande = banque.demander("CAL", *jours(suite, 3))
    assert demande.code == 0, demande
    avant = etat()
    refus = banque.valider("CAL", demande.reference)
    assert (refus.code, refus.motif, etat()) == (12, "28", avant)
    ecrire_les_envois()
    assert banque.valider("CAL", demande.reference).code == 0
    ecrire_les_envois()


@pytest.mark.regle("SOC-RG-07", "SOC-RG-09")
def test_ajouter_au_calendrier_deja_charge(banque):
    """Le calendrier entier est contrôlé : un ajout qui laisse un trou, avant ou après, est refusé."""
    dernier = PREMIER + timedelta(NB_JOURS + 2)
    avant = etat()
    for debut in (dernier + timedelta(2), PREMIER - timedelta(2)):
        compte = banque.demander("CAL", *jours(debut, 1))
        assert (compte.code, compte.motif) == (12, "27")
    assert etat() == avant
    # Refusée après avoir écrit deux jours : la trace dit zéro, car rien n'est resté.
    refus = banque.valider("CAL", banque.eloignee)
    assert (refus.code, refus.motif, etat()) == (12, "27", avant)
    assert outil.lignes(BASE, DERNIERE_FIN)[0].endswith(" 12 3 0")
    # Avant la première ouverture, le passé peut être chargé.
    banque.appliquer("CAL", *jours(PREMIER - timedelta(1), 1))
    ecrire_les_envois()


@pytest.mark.regle("SOC-RG-12", "SOC-RG-10", "SOC-RG-08")
def test_parametre_controle(banque):
    code = "CAL-JOURS-MINI"
    avant = etat()
    for valeur, objet, motif in (
        ("365", code, "74"),
        ("3651", code, "75"),
        ("0400", code, "73"),
        ("400,0", code, "73"),
        ("400", "INCONNU", "29"),
        ("", code, "55"),
    ):
        compte = banque.demander("PAR", detail("20260101", valeur, objet))
        assert (compte.code, compte.motif) == (12, motif), (valeur, compte)
    sans = banque.demander("OUV", detail(OUVERTE))
    assert (sans.code, sans.motif, etat()) == (12, "35", avant)
    banque.appliquer("PAR", detail("20260101", "400", code))
    banque.appliquer("PAR", detail("20370101", "366", code), detail("20380101", "3650", code))


@pytest.mark.regle("SOC-RG-12")
def test_parametre_texte(banque):
    sql(
        "INSERT INTO TBSOCPAR VALUES ('ESSAI-TEXTE','T',NULL,NULL);\nINSERT INTO TBSOCPAR VALUES "
        "('ESSAI-DELAI','N','1','999');\nINSERT INTO TBSOCLIS VALUES ('ESSAI-TEXTE','OUI')"
    )
    comptes = [banque.demander("PAR", detail("20260101", v, "ESSAI-TEXTE")) for v in ("OUI", "NON")]
    assert [(c.code, c.motif) for c in comptes] == [(0, ""), (12, "76")]


@pytest.mark.regle("SOC-RG-01", "SOC-RG-02", "SOC-RG-08")
def test_demander_l_ouverture(banque):
    """Le jour précédent et le jour suivant doivent être connus. 400 jours : code 0 ; 399 : alerte, code 4."""
    dernier = PREMIER + timedelta(NB_JOURS + 2)
    sql("INSERT INTO TBSOCVAL SELECT 'CAL-JOURS-MINI', '2036-01-01', '400', MIN(DEC_REF) FROM TBSOCDEC")
    ouvrables = [j for j in (dernier - timedelta(n) for n in range(420)) if ouvre(j) == "O"]
    juste = next(j for j in ouvrables if (dernier - j).days >= 400)
    court = next(j for j in reversed(ouvrables) if (dernier - j).days < 400)
    comptes = [banque.demander("OUV", detail(ecrit(j))) for j in (PREMIER, ouvrables[0], juste, court)]
    assert [(c.code, c.motif) for c in comptes] == [(12, "37"), (12, "38"), (0, ""), (4, "")], comptes
    assert any("CALENDRIER COURT" in ligne for ligne in comptes[3].lignes)
    ferme = banque.demander("OUV", detail("20261225"))
    deux = banque.demander("OUV", detail(OUVERTE), detail(DEMAIN))
    assert [(c.code, c.motif) for c in (ferme, deux)] == [(12, "57"), (12, "20")]


@pytest.mark.regle("SOC-RG-05")
def test_attendre_un_traitement(banque):
    banque.appliquer("ATT", detail("20261201", objet="PGVIRIMP"))
    # Deux traitements dans une seule action : leurs périodes ne se mélangent pas.
    banque.appliquer(
        "ATT",
        detail("20261201", objet="PGVIEUX"),
        detail("20261202", objet="PGAUTRE"),
        detail("20261210", objet="PGVIEUX", sens="X"),
    )
    # Une période finie, puis une autre. Une seule action peut faire les deux.
    banque.appliquer(
        "ATT",
        detail("20261201", objet="PGFINI"),
        detail("20261222", objet="PGFINI", sens="X"),
        detail("20270104", objet="PGFINI"),
    )
    assert [ligne for ligne in etat() if ligne.startswith("ATT")] == [
        "ATT PGAUTRE 2026-12-02",
        "ATT PGFINI  2026-12-012026-12-22",
        "ATT PGFINI  2027-01-04",
        "ATT PGVIEUX 2026-12-012026-12-10",
        "ATT PGVIRIMP2026-12-01",
    ]


@pytest.mark.regle("SOC-RG-14", "SOC-RG-17")
def test_en_meme_temps_avant_la_premiere_ouverture(banque):
    """Aucune journée à verrouiller : les deux actions s'attendent quand même."""
    contenu = banque.fichier(action(cle="NEUVE"), detail("20260105", "401", "CAL-JOURS-MINI"), emetteur="NEU")
    premier = banque.lancer(contenu, "P00012")
    time.sleep(1.5)
    second = banque.lancer(contenu)
    comptes = [premier.compte(), second.compte()]
    assert [c.code for c in comptes] == [0, 0], comptes
    assert comptes[0].reference == comptes[1].reference != ""


@pytest.mark.regle("SOC-RG-01", "SOC-RG-04", "SOC-RG-18")
def test_premiere_ouverture(banque):
    """L'ouverture échoue à chaque appel de la base sans rien changer, puis réussit."""
    demande = banque.demander("OUV", detail(OUVERTE))
    assert demande.code == 0, demande
    # Une demande faite avant l'ouverture, et dépassée quand on la validera.
    banque.depassee = banque.demander("PAR", detail(OUVERTE, "5", "ESSAI-DELAI")).reference
    banque.autre_ouverture = banque.demander("OUV", detail(DEMAIN)).reference
    contenu = banque.fichier(action("V", genre="OUV", agent="AGT002", cle="OUVERTURE", ref=demande.reference))
    panne_partout(banque, contenu)
    lignes = etat()
    assert "COU 2026-12-23" in lignes
    assert any(ligne.startswith("ENV JOURNEE   SOC1") and ligne.endswith("2026-12-23") for ligne in lignes), lignes
    banque.numeros["VIR"] += 1
    ecrire_les_envois()


@pytest.mark.regle("SOC-RG-18", "SOC-RG-11", "SOC-RG-01")
def test_les_regles_sont_controlees_a_nouveau_a_la_validation(banque):
    avant = etat()
    comptes = [banque.valider("PAR", banque.depassee), banque.valider("OUV", banque.autre_ouverture)]
    assert [(c.code, c.motif) for c in comptes] == [(12, "50"), (12, "56")]
    assert etat() == avant


# --- Journée ouverte


@pytest.mark.regle("SOC-RG-09", "SOC-RG-07")
def test_fermer_un_jour(banque):
    """Accepté et signalé, à la demande comme à la validation ; le jour ouvert ne change plus."""
    for jour in ("20270104", DEMAIN):
        demande = banque.demander("CAL", detail(jour, "N"))
        assert demande.code == 4 and any(jour in ligne and "ECART" in ligne for ligne in demande.lignes), demande
        validation = banque.valider("CAL", demande.reference)
        assert validation.code == 4 and any("ECART" in ligne for ligne in validation.lignes), validation
        ecrire_les_envois()
    refus = banque.demander("CAL", detail(OUVERTE, "N"))
    assert (refus.code, refus.motif) == (12, "50")
    assert outil.lignes(BASE, "SELECT CHAR(CAL_DATE, ISO) FROM SOC.TBSOCCAL WHERE CAL_OUVRE = 'N'")[:2] == [
        "2026-12-20",
        "2026-12-24",
    ]


@pytest.mark.regle("SOC-RG-18")
def test_deux_personnes(banque):
    ligne = detail("20270115", "30", "ESSAI-DELAI")
    demande = banque.demander("PAR", ligne)
    avant = etat()
    assert not any("ESSAI-DELAI" in x and x.startswith("VAL") and "2027-01-15" in x for x in avant)
    cas = [
        ({"agent": "AGT001", "cle": "MEME"}, "PAR", demande.reference, "46"),
        ({"agent": "agt002"}, "PAR", demande.reference, "44"),
        ({"agent": ""}, "PAR", demande.reference, "44"),
        ({"cle": ""}, "PAR", demande.reference, "45"),
        ({}, "ATT", demande.reference, "21"),
        ({}, "PAR", "SOC202612239999999999", "21"),
    ]
    for champs, genre, reference, motif in cas:
        compte = banque.valider(genre, reference, **champs)
        assert (compte.code, compte.motif) == (12, motif), (champs, compte)
    assert etat() == avant
    assert banque.envoyer(action("X", cle="Z"), ligne).motif == "42"
    assert banque.envoyer(action(genre="XXX", cle="Z"), ligne).motif == "43"
    assert banque.valider("PAR", demande.reference, cle="DEUX").code == 0
    assert banque.valider("PAR", demande.reference).motif == "25"
    assert outil.lignes(
        BASE,
        "SELECT REJ_AGENT CONCAT REJ_CLE CONCAT ' ' CONCAT REJ_MOTIF FROM SOC.TBSOCREJ"
        " WHERE REJ_MOTIF IN ('42', '43', '46')",
    ) == ["AGT001MEME 46", "AGT001Z 42", "AGT001Z 43"]


@pytest.mark.regle("SOC-RG-14", "SOC-RG-17")
def test_demande_rejouee(banque):
    """Même clé, même contenu : même référence. Un seul caractère de différence : refus."""
    lignes = [detail("20270201", "30", "ESSAI-DELAI"), detail("20270202", "31", "ESSAI-DELAI")]
    premiere = banque.demander("PAR", *lignes, cle="REJEU")
    seconde = banque.demander("PAR", *lignes, cle="REJEU")
    assert (premiere.code, seconde.code, seconde.reference) == (0, 0, premiere.reference)
    avant = etat()
    autres = [
        lignes[:1],
        lignes[::-1],
        [*lignes, detail("20270203", "31", "ESSAI-DELAI")],
        [lignes[0], detail("20270202", "32", "ESSAI-DELAI")],
        [lignes[0], detail("20270203", "31", "ESSAI-DELAI")],
        [lignes[0], detail("20270202", "31", "ESSAI-DELAJ")],
        [lignes[0], detail("20270202", "31", "ESSAI-DELAI", sens="X")],
    ]
    for autre in autres:
        compte = banque.demander("PAR", *autre, cle="REJEU")
        assert (compte.code, compte.motif) == (12, "24"), (autre, compte)
    assert banque.demander("ATT", *lignes, cle="REJEU").motif == "24"
    # La même clé d'un autre agent est une autre demande.
    assert banque.demander("PAR", *lignes, cle="REJEU2", agent="AGT003").reference != premiere.reference
    etapes = [
        banque.valider("PAR", premiere.reference, cle="REJEUV"),
        banque.valider("PAR", premiere.reference, cle="REJEUV"),
    ]
    assert [(c.code, c.reference) for c in etapes] == [(0, premiere.reference)] * 2
    assert banque.valider("ATT", premiere.reference, cle="REJEUV").motif == "24"
    assert banque.valider("PAR", banque.depassee, cle="REJEUV").motif == "24"
    # Seul le compteur de références a changé de ligne : tout le reste est encore là.
    assert {ligne for ligne in avant if not ligne.startswith("CPT")} <= set(etat())


@pytest.mark.regle("SOC-RG-17", "SOC-RG-16")
def test_envois_dans_l_ordre(banque):
    def contenu(numero, cle, reserve="", version="01.00"):
        corps = [action(cle=cle, agent="AGT007"), detail("20270301", "30", "ESSAI-DELAI", reserve=reserve)]
        return octets(entete(numero, "ORD", date="20261222", version=version), *corps, fin(2))

    un = banque.lancer(contenu(1, "O1", version="01.03", reserve="NOUVELLE ZONE")).compte()
    assert un.code == 0, un
    apres_un = etat()
    # La date gardée est celle de l'émetteur, pas celle de la banque.
    assert any(ligne.startswith("ENV DEMANDE   ORD1") and ligne.endswith("2026-12-22") for ligne in apres_un)
    trou = banque.lancer(contenu(3, "O3")).compte()
    autre = banque.lancer(contenu(1, "O1", version="01.03", reserve="NOUVELLE ZONF")).compte()
    encore = banque.lancer(contenu(1, "O1", version="01.03", reserve="NOUVELLE ZONE")).compte()
    assert [(c.code, c.motif) for c in (trou, autre, encore)] == [(12, "22"), (12, "23"), (0, "")]
    assert (encore.reference, etat()) == (un.reference, apres_un)
    assert [banque.lancer(contenu(n, f"O{n}")).compte().code for n in (2, 3)] == [0, 0]
    assert banque.lancer(contenu(1, "O1", version="01.03", reserve="NOUVELLE ZONE")).compte().code == 0


@pytest.mark.regle("SOC-RG-11")
def test_changer_et_annuler_une_valeur(banque):
    code = "ESSAI-DELAI"
    banque.appliquer("PAR", detail("20270401", "40", code), detail("20370101", "40", code))
    avant = etat()
    cas = [
        ([detail(OUVERTE, "5", code)], "50"),
        ([detail("20270401", "41", code)], "30"),
        ([detail("20270402", "", code, "X")], "35"),
        ([detail("20270402", "41", code), detail("20270402", "", code, "X")], "35"),
        ([detail("20270401", "", code, "X")] * 2, "26"),
        ([detail("20270401", "41", code), detail("20270401", "", code, "X")], "30"),
        # Annuler une valeur n'en libère pas une autre : autre jour, puis autre paramètre.
        ([detail("20270401", "", code, "X"), detail("20270201", "41", code)], "30"),
        ([detail("20370101", "", code, "X"), detail("20370101", "367", "CAL-JOURS-MINI")], "30"),
    ]
    for lignes, motif in cas:
        compte = banque.demander("PAR", *lignes)
        assert (compte.code, compte.motif) == (12, motif), (lignes, compte)
    assert etat() == avant
    # Remplacer une valeur future : l'annuler puis en poser une autre, dans une seule action.
    banque.appliquer(
        "PAR", detail(DEMAIN, "8", code), detail("20270401", "", code, "X"), detail("20270401", "42", code)
    )
    apres = etat()
    assert "VAL ESSAI-DELAI     2027-04-0142" in apres and "VAL ESSAI-DELAI     2026-12-248" in apres
    assert "VAL ESSAI-DELAI     2027-04-0140" not in apres
    banque.appliquer("PAR", detail("20270401", "", code, "X"))
    assert "VAL ESSAI-DELAI     2027-04-0142" not in etat()


@pytest.mark.regle("SOC-RG-05")
def test_periodes_d_un_traitement(banque):
    avant = etat()
    cas = [
        ([detail(DEMAIN, objet="PGVIRIMP")], "36"),
        ([detail(DEMAIN, objet="PGINCONU", sens="X")], "36"),
        ([detail("20261222", objet="PGVIRIMP", sens="X")], "50"),
        ([detail("20270103", objet="PGFINI", sens="X")], "36"),
        ([detail(DEMAIN, objet="PGVIRIMP", sens="X"), detail(DEMAIN, objet="PGVIRIMP")], "36"),
        ([detail(DEMAIN, objet="PGNEUF"), detail("20270105", objet="PGNEUF")], "36"),
        # Une période finie avant la journée ouverte ne change plus.
        ([detail(DEMAIN, objet="PGVIEUX", sens="X")], "36"),
        (
            [
                detail(DEMAIN, objet="PGVIRIMP", sens="X"),
                detail("20270105", objet="PGVIRIMP"),
                detail("20270106", objet="PGVIRIMP"),
            ],
            "36",
        ),
    ]
    for lignes, motif in cas:
        compte = banque.demander("ATT", *lignes)
        assert (compte.code, compte.motif) == (12, motif), (lignes, compte)
    assert etat() == avant
    banque.appliquer("ATT", detail(OUVERTE, objet="PGVIRIMP", sens="X"), detail(DEMAIN, objet="PGVIRIMP"))
    banque.appliquer("ATT", detail(DEMAIN, objet="PGCOURT"), detail(DEMAIN, objet="PGCOURT", sens="X"))
    # Une fin encore à venir peut être repoussée.
    banque.appliquer("ATT", detail("20270110", objet="PGCOURT", sens="X"))
    assert {ligne for ligne in etat() if ligne.startswith("ATT")} - set(avant) == {
        "ATT PGVIRIMP2026-12-012026-12-23",
        "ATT PGVIRIMP2026-12-24",
        "ATT PGCOURT 2026-12-242027-01-10",
    }


@pytest.mark.regle("SOC-RG-19")
def test_traces_d_un_passage(banque):
    demande = banque.demander("PAR", detail("20270501", "50", "ESSAI-DELAI"), detail("20270502", "51", "ESSAI-DELAI"))
    assert outil.lignes(BASE, DERNIERE_FIN) == ["2026-12-23 0 5 3"]
    banque.valider("PAR", demande.reference)
    assert outil.lignes(BASE, DERNIERE_FIN) == ["2026-12-23 0 3 3"]
    banque.valider("PAR", demande.reference)
    assert outil.lignes(BASE, DERNIERE_FIN) == ["2026-12-23 12 3 0"]


# --- Pannes


@pytest.mark.regle("SOC-RG-04", "SOC-RG-19")
@pytest.mark.parametrize("genre", ["CAL", "PAR", "ATT"])
def test_panne_a_chaque_appel(banque, genre):
    lignes = {
        "CAL": [detail("20270108", "N")],
        "PAR": [detail("20270601", "60", "ESSAI-DELAI"), detail("20270602", "61", "ESSAI-DELAI")],
        "ATT": [detail("20270601", objet="PGPANNE"), detail("20270602", objet="PGPANNE", sens="X")],
    }[genre]
    ecrire_les_envois()
    cle = f"PANNE{genre}"
    panne_partout(banque, banque.fichier(action(genre=genre, cle=cle), *lignes))
    banque.numeros["VIR"] += 1
    reference = banque.demander(genre, *lignes, cle=cle).reference
    assert reference
    panne_partout(banque, banque.fichier(action("V", genre, "AGT002", cle, reference)))
    banque.numeros["VIR"] += 1
    assert banque.valider(genre, reference, cle=cle).code == 0
    ecrire_les_envois()


@pytest.mark.regle("SOC-RG-14", "SOC-RG-13")
def test_reponse_perdue(banque):
    """La base a validé, mais la réponse est perdue : code 12 sans référence, puis la relance la donne."""
    contenu = banque.fichier(action(cle="PERDUE"), detail("20270701", "70", "ESSAI-DELAI"))
    # Le nombre d'appels d'une demande semblable, faite avec une autre clé et un autre émetteur.
    temoin = banque.fichier(action(cle="TEMOIN"), detail("20270702", "70", "ESSAI-DELAI"), emetteur="TEM")
    nombre = banque.lancer(temoin, "N00000").compte().appels
    perdue = banque.lancer(contenu, f"A{nombre - 1:05}").compte()
    assert (perdue.code, perdue.reference) == (12, "")
    apres = etat()
    relance = banque.lancer(contenu).compte()
    assert relance.code == 0 and any(relance.reference in ligne and "PERDUE" in ligne for ligne in apres)
    assert etat() == apres
    banque.numeros["VIR"] += 1


@pytest.mark.regle("SOC-RG-19")
def test_connexion_perdue(banque):
    """À partir d'un appel, plus aucun ne passe : code 12, jamais de référence, et le programme s'arrête."""
    contenu = banque.fichier(action(cle="COUPURE"), detail("20270703", "70", "ESSAI-DELAI"), emetteur="COU")
    for numero in (1, 2, 3, 5, 9, 14):
        compte = banque.lancer(contenu, f"C{numero:05}").compte()
        assert (compte.code, compte.reference) == (12, ""), (numero, compte)
        assert compte.appels <= numero + 2


@pytest.mark.regle("SOC-RG-04", "SOC-RG-19")
def test_programme_tue(banque):
    """Tué juste avant la validation finale : le début reste, sans fin. La relance réussit."""
    contenu = banque.fichier(action(cle="TUE"), detail("20270801", "80", "ESSAI-DELAI"), emetteur="TUE")
    temoin = banque.fichier(action(cle="TUETEM"), detail("20270802", "80", "ESSAI-DELAI"), emetteur="TUT")
    nombre = banque.lancer(temoin, "N00000").compte().appels
    avant = etat()
    lancement = banque.lancer(contenu, f"P{nombre - 1:05}")
    time.sleep(2.5)
    assert lancement.processus.poll() is None, "le programme devait être en pause"
    lancement.processus.kill()
    lancement.processus.communicate()
    assert etat() == avant
    sans_fin = "SELECT CHAR(COUNT(*)) FROM SOC.TBSOCPAS LEFT JOIN SOC.TBSOCFIN ON FIN_NUMERO = PAS_NUMERO"
    assert int(outil.lignes(BASE, f"{sans_fin} WHERE FIN_NUMERO IS NULL")[0]) >= 1
    assert banque.lancer(contenu).compte().code == 0


# --- En même temps


@pytest.mark.regle("SOC-RG-14", "SOC-RG-17")
def test_le_meme_fichier_deux_fois_en_meme_temps(banque):
    contenu = banque.fichier(action(cle="ENSEMBLE"), detail("20270901", "90", "ESSAI-DELAI"), emetteur="ENS")
    # La pause vient après le verrou de la journée : le second fichier l'attend.
    premier = banque.lancer(contenu, "P00012")
    time.sleep(1.5)
    second = banque.lancer(contenu)
    comptes = [premier.compte(), second.compte()]
    assert [c.code for c in comptes] == [0, 0], comptes
    assert comptes[0].reference == comptes[1].reference != ""
    assert sum("ENSEMBLE" in ligne for ligne in etat()) == 1


@pytest.mark.regle("SOC-RG-18")
def test_deux_valideurs_en_meme_temps(banque):
    reference = banque.demander("PAR", detail("20271001", "10", "ESSAI-DELAI")).reference
    fichiers = [
        banque.fichier(action("V", "PAR", agent, "MEMETEMPS", reference), emetteur=emetteur)
        for agent, emetteur in (("AGT002", "VAA"), ("AGT003", "VAB"))
    ]
    premier = banque.lancer(fichiers[0], "P00012")
    time.sleep(1.5)
    second = banque.lancer(fichiers[1])
    comptes = [premier.compte(), second.compte()]
    assert [(c.code, c.motif) for c in comptes] == [(0, ""), (12, "25")], comptes
