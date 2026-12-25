"""Barrières de la base : chaque cas interdit est tenté pour de vrai.

Demande Db2 : lancer avec SOC_DB2=1. Une base jetable est créée, puis supprimée.
Chaque cas prépare ses données, tente un dernier ordre, puis annule tout.
"""

import os
import re
from typing import NamedTuple

import pytest

import acces
import base as outil

BASE = "SOCTEST"
FAIT = "fait"
REF1, REF2, REF3 = (f"SOC20261222000000000{n}" for n in (1, 2, 3))
# Table de trace -> une colonne à modifier.
TRACES = {"PAS": "PAS_TRAIT = 'X'", "FIN": "FIN_LUS = 9", "INV": "INV_PASSAGE = 1",
          "ACT": "ACT_CLE = 'Z'", "DET": "DET_VALEUR = 'Z'",
          "DEC": "DEC_CLE = 'Z'", "REJ": "REJ_MOTIF = '99'", "JOU": "JOU_HEURE = CURRENT TIMESTAMP",
          "ENV": "ENV_DATE = '2027-01-01'", "ECR": "ECR_PASSAGE = 2"}
TABLES = {*TRACES, "VER", "CAL", "COU", "PAR", "LIS", "VAL", "ATT", "CPT"}


class Cas(NamedTuple):
    nom: str
    regle: str
    attendu: str  # FAIT, ou l'état SQL du refus
    ordres: tuple[str, ...]  # le dernier est l'essai, les autres doivent réussir


def val(effet: str, action: str = REF1, code: str = "ESSAI-DELAI") -> str:
    return f"INSERT INTO TBSOCVAL VALUES ('{code}','{effet}','5','{action}')"


def att(debut: str, trait: str = "PGVIRIMP", action: str = REF1) -> str:
    return f"INSERT INTO TBSOCATT VALUES ('{trait}','{debut}',NULL,'{action}')"


def cal(jour: str, ouvre: str = "O") -> str:
    return f"INSERT INTO TBSOCCAL VALUES ('{jour}','{ouvre}')"


def jou(jour: str, suivante: str) -> str:
    return f"INSERT INTO TBSOCJOU VALUES ('{jour}','{suivante}',1,CURRENT TIMESTAMP)"


def cou(jour: str, cle: str = "1") -> str:
    return f"INSERT INTO TBSOCCOU VALUES ('{cle}','{jour}',1)"


def avancer(jour: str) -> str:
    return f"UPDATE TBSOCCOU SET COU_DATE = '{jour}'"


def act(ref: str, agent: str, cle: str, genre: str = "PAR") -> str:
    return f"INSERT INTO TBSOCACT VALUES ('{ref}','{genre}','{agent}','{cle}',1)"


def dec(ref: str, demandeur: str, valideur: str, cle: str = "V9") -> str:
    return f"INSERT INTO TBSOCDEC VALUES ('{ref}','{demandeur}','{valideur}','{cle}',1)"


def pas(numero: str) -> str:
    return f"INSERT INTO TBSOCPAS VALUES ({numero},'PGSOCACT','00.01.00',NULL,CURRENT TIMESTAMP)"


def fin(numero: int, code: int) -> str:
    return f"INSERT INTO TBSOCFIN VALUES ({numero},CURRENT TIMESTAMP,{code},1,1)"


def inv(numero: int, passage: int) -> str:
    return f"INSERT INTO TBSOCINV VALUES ({numero},{passage})"


def env(numero: int, emetteur: str = "VIR", empreinte: str = "'E'") -> str:
    return f"INSERT INTO TBSOCENV VALUES ('DEMANDE','{emetteur}',{numero},'2026-12-23',{empreinte},1)"


# Base installée, avant la première ouverture : passages, calendrier et action validée.
NEUVE = [*[pas("NEXT VALUE FOR SQSOCPAS")] * 3, fin(1, 0), fin(3, 4),
         *(cal(f"2026-12-{jour}", ouvre) for jour, ouvre in
           ((21, "O"), (22, "O"), (23, "O"), (24, "O"), (25, "N"), (26, "N"), (27, "N"), (28, "O"), (29, "O"))),
         act(REF1, "AGT001", "A1"), dec(REF1, "AGT001", "AGT002", "V1"), act(REF2, "AGT001", "A2"),
         f"INSERT INTO TBSOCDET VALUES ('{REF1}',1,'A','ESSAI-DELAI','2026-12-01','5')",
         "INSERT INTO TBSOCREJ VALUES (2,'AGT001','A3','46')",
         "INSERT INTO TBSOCPAR VALUES ('ESSAI-DELAI','N','1','999')",
         env(1), "INSERT INTO TBSOCECR VALUES ('JOURNEE',1,1)",
         "INSERT INTO TBSOCCPT VALUES ('SOC','2026-12-22',3)"]
# Un passage à refaire : la table est venue après la version 0.1.0.
REFAIRE = [inv(3, 2)]
# Puis la banque ouvre le 22, ferme le 22 et ouvre le 23.
OUVERTE = [val("2026-12-01"), val("2026-12-23"), val("2026-12-28"), att("2026-12-01"), att("2026-12-28", "PGFUTUR"),
           att("2026-12-01", "PGFINI"), "UPDATE TBSOCATT SET ATT_FIN = '2026-12-22' WHERE ATT_TRAIT = 'PGFINI'",
           cou("2026-12-22"), jou("2026-12-22", "2026-12-23"), avancer("2026-12-23")]

CAS_NEUVE = [
    Cas("premiere ouverture", "SOC-RG-01", FAIT, (cou("2026-12-22"),)),
    Cas("passage inconnu COU", "SOC-RG-19", "23503", (cou("2026-12-22").replace(",1)", ",999)"),)),
    Cas("ouvrir un jour ferme", "SOC-RG-02", "75003", (cou("2026-12-25"),)),
    Cas("ouvrir un jour absent du calendrier", "SOC-RG-02", "75003", (cou("2027-06-01"),)),
    Cas("fermer sans journee ouverte", "SOC-RG-01", "75003", (jou("2026-12-22", "2026-12-23"),)),
    Cas("charger le passe du calendrier", "SOC-RG-09", FAIT, (cal("2020-01-02"),)),
    Cas("corriger le calendrier", "SOC-RG-09", FAIT,
        ("UPDATE TBSOCCAL SET CAL_OUVRE = 'N' WHERE CAL_DATE = '2026-12-21'",)),
    Cas("effacer un jour avant ouverture", "SOC-RG-07", "75002",
        ("DELETE FROM TBSOCCAL WHERE CAL_DATE = '2026-12-29'",)),
    Cas("valeur passee avant ouverture", "SOC-RG-11", FAIT, (val("2020-01-01"),)),
    Cas("traitement passe avant ouverture", "SOC-RG-05", FAIT, (att("2020-01-01"),)),
]
CAS_OUVERTE = [
    Cas("deuxieme journee, meme cle", "SOC-RG-01", "23505", (cou("2026-12-24"),)),
    Cas("deuxieme journee, autre cle", "SOC-RG-01", "23513", (cou("2026-12-24", "2"),)),
    Cas("effacer la journee ouverte", "SOC-RG-01", "75003", ("DELETE FROM TBSOCCOU",)),
    Cas("avancer au jour suivant", "SOC-RG-02", FAIT, (jou("2026-12-23", "2026-12-24"), avancer("2026-12-24"))),
    Cas("passer Noel et le week-end", "SOC-RG-02", FAIT,
        (jou("2026-12-23", "2026-12-24"), avancer("2026-12-24"),
         jou("2026-12-24", "2026-12-28"), avancer("2026-12-28"))),
    Cas("sauter le 24", "SOC-RG-02", "75003", (jou("2026-12-23", "2026-12-28"), avancer("2026-12-28"))),
    Cas("choisir Noel", "SOC-RG-02", "75003",
        (jou("2026-12-23", "2026-12-24"), avancer("2026-12-24"),
         jou("2026-12-24", "2026-12-25"), avancer("2026-12-25"))),
    Cas("reculer", "SOC-RG-02", "75003", (avancer("2026-12-22"),)),
    Cas("avancer sans inscrire la fermeture", "SOC-RG-04", "75003", (avancer("2026-12-24"),)),
    Cas("avancer ailleurs que la fermeture", "SOC-RG-04", "75003",
        (jou("2026-12-23", "2026-12-28"), avancer("2026-12-24"))),
    Cas("inscrire une autre fermeture", "SOC-RG-03", "75003", (jou("2026-12-24", "2026-12-28"),)),
    Cas("refermer une journee fermee", "SOC-RG-03", "75003", (jou("2026-12-22", "2026-12-23"),)),
    Cas("suivante avant la date", "SOC-RG-02", "23513", (jou("2026-12-23", "2026-12-22"),)),
    Cas("effacer un jour futur", "SOC-RG-07", "75002", ("DELETE FROM TBSOCCAL WHERE CAL_DATE = '2026-12-29'",)),
    Cas("deplacer un jour futur", "SOC-RG-07", "75002",
        ("UPDATE TBSOCCAL SET CAL_DATE = '2027-01-15' WHERE CAL_DATE = '2026-12-29'",)),
    Cas("jour en double", "SOC-RG-07", "23505", (cal("2026-12-29"),)),
    Cas("mention inconnue", "SOC-RG-07", "23513", (cal("2026-12-30", "X"),)),
    Cas("fermer le lendemain", "SOC-RG-09", FAIT,
        ("UPDATE TBSOCCAL SET CAL_OUVRE = 'N' WHERE CAL_DATE = '2026-12-24'",)),
    Cas("fermer la journee ouverte au calendrier", "SOC-RG-09", "75002",
        ("UPDATE TBSOCCAL SET CAL_OUVRE = 'N' WHERE CAL_DATE = '2026-12-23'",)),
    Cas("ajouter un jour futur", "SOC-RG-09", FAIT, (cal("2026-12-30"),)),
    Cas("ajouter un jour passe", "SOC-RG-09", "75002", (cal("2026-12-20"),)),
    Cas("valeur au lendemain", "SOC-RG-11", FAIT, (val("2026-12-24"),)),
    Cas("valeur a la journee ouverte", "SOC-RG-11", "75002", (val("2026-12-23"),)),
    Cas("annuler une valeur future", "SOC-RG-11", FAIT, ("DELETE FROM TBSOCVAL WHERE VAL_EFFET = '2026-12-28'",)),
    Cas("annuler une valeur en vigueur", "SOC-RG-11", "75002",
        ("DELETE FROM TBSOCVAL WHERE VAL_EFFET = '2026-12-01'",)),
    Cas("annuler une valeur du jour", "SOC-RG-11", "75002", ("DELETE FROM TBSOCVAL WHERE VAL_EFFET = '2026-12-23'",)),
    Cas("modifier une valeur future", "SOC-RG-11", "75002",
        ("UPDATE TBSOCVAL SET VAL_VALEUR = '6' WHERE VAL_EFFET = '2026-12-28'",)),
    Cas("deux valeurs a la meme date", "SOC-RG-10", "23505", (val("2026-12-28"),)),
    Cas("valeur d un parametre inconnu", "SOC-RG-12", "23503", (val("2026-12-24", code="INCONNU"),)),
    Cas("type de parametre inconnu", "SOC-RG-12", "23513",
        ("INSERT INTO TBSOCPAR VALUES ('P','X','1','9')",)),
    Cas("nombre sans bornes", "SOC-RG-12", "23513", ("INSERT INTO TBSOCPAR VALUES ('P','N',NULL,NULL)",)),
    Cas("texte sans bornes", "SOC-RG-12", FAIT, ("INSERT INTO TBSOCPAR VALUES ('P','T',NULL,NULL)",)),
    Cas("traitement au lendemain", "SOC-RG-05", FAIT, (att("2026-12-24"),)),
    Cas("traitement a la journee ouverte", "SOC-RG-05", "75002", (att("2026-12-23"),)),
    Cas("effacer un traitement attendu", "SOC-RG-05", "75002", ("DELETE FROM TBSOCATT WHERE ATT_TRAIT = 'PGFUTUR'",)),
    Cas("mettre fin a la journee ouverte", "SOC-RG-05", FAIT,
        ("UPDATE TBSOCATT SET ATT_FIN = '2026-12-23' WHERE ATT_TRAIT = 'PGVIRIMP'",)),
    Cas("mettre fin hier", "SOC-RG-05", "75002",
        ("UPDATE TBSOCATT SET ATT_FIN = '2026-12-22' WHERE ATT_TRAIT = 'PGVIRIMP'",)),
    Cas("ranimer un traitement fini", "SOC-RG-05", "75002",
        ("UPDATE TBSOCATT SET ATT_FIN = '2026-12-29' WHERE ATT_TRAIT = 'PGFINI'",)),
    Cas("retirer une fin", "SOC-RG-05", "75002",
        ("UPDATE TBSOCATT SET ATT_FIN = '2026-12-28' WHERE ATT_TRAIT = 'PGVIRIMP'",
         "UPDATE TBSOCATT SET ATT_FIN = NULL WHERE ATT_TRAIT = 'PGVIRIMP'")),
    # La fin est posée aussi : le refus vient alors de la colonne changée.
    Cas("changer le nom d un traitement", "SOC-RG-05", "75002",
        ("UPDATE TBSOCATT SET ATT_TRAIT = 'AUTRE', ATT_FIN = '2026-12-29' WHERE ATT_TRAIT = 'PGFUTUR'",)),
    Cas("changer le debut d un traitement", "SOC-RG-05", "75002",
        ("UPDATE TBSOCATT SET ATT_DEBUT = '2026-12-27', ATT_FIN = '2026-12-29' WHERE ATT_TRAIT = 'PGFUTUR'",)),
    Cas("changer l action d un traitement", "SOC-RG-05", "75002",
        (dec(REF2, "AGT001", "AGT002"),
         f"UPDATE TBSOCATT SET ATT_ACTION = '{REF2}', ATT_FIN = '2026-12-29' WHERE ATT_TRAIT = 'PGFUTUR'")),
    Cas("fin avant le debut", "SOC-RG-05", "23513",
        ("UPDATE TBSOCATT SET ATT_FIN = '2026-12-27' WHERE ATT_TRAIT = 'PGFUTUR'",)),
    Cas("deux personnes", "SOC-RG-18", FAIT, (dec(REF2, "AGT001", "AGT002"),)),
    Cas("une seule personne", "SOC-RG-18", "23513", (dec(REF2, "AGT001", "AGT001"),)),
    Cas("mentir sur le demandeur", "SOC-RG-18", "23503", (dec(REF2, "AGT003", "AGT001"),)),
    Cas("valider sans demande", "SOC-RG-18", "23503", (dec(REF3, "AGT001", "AGT002"),)),
    Cas("valider deux fois", "SOC-RG-18", "23505", (dec(REF1, "AGT001", "AGT003"),)),
    Cas("valeur sans validation", "SOC-RG-18", "23503", (val("2026-12-24", REF2),)),
    Cas("traitement sans validation", "SOC-RG-18", "23503", (att("2026-12-24", action=REF2),)),
    Cas("type d action inconnu", "SOC-RG-18", "23513", (act(REF3, "AGT001", "A9", "XXX"),)),
    Cas("cle de demande rejouee", "SOC-RG-14", "23505", (act(REF3, "AGT001", "A1"),)),
    Cas("meme cle, autre agent", "SOC-RG-14", FAIT, (act(REF3, "AGT002", "A1"),)),
    Cas("cle de validation rejouee", "SOC-RG-14", "23505", (dec(REF2, "AGT001", "AGT002", "V1"),)),
    Cas("reference en double", "SOC-RG-13", "23505", (act(REF1, "AGT009", "A9"),)),
    Cas("compteur suivant", "SOC-RG-13", FAIT, ("UPDATE TBSOCCPT SET CPT_DERNIER = CPT_DERNIER + 1",)),
    Cas("compteur au maximum", "SOC-RG-13", FAIT, ("UPDATE TBSOCCPT SET CPT_DERNIER = 9999999999",)),
    Cas("compteur au dela du maximum", "SOC-RG-13", "23513", ("UPDATE TBSOCCPT SET CPT_DERNIER = 10000000000",)),
    Cas("compteur qui recule", "SOC-RG-13", "75004", ("UPDATE TBSOCCPT SET CPT_DERNIER = 2",)),
    Cas("compteur qui stagne", "SOC-RG-13", "75004", ("UPDATE TBSOCCPT SET CPT_DERNIER = 3",)),
    Cas("compteur deplace", "SOC-RG-13", "75004", ("UPDATE TBSOCCPT SET CPT_DATE = '2026-12-23', CPT_DERNIER = 4",)),
    Cas("compteur d un autre perimetre", "SOC-RG-13", "75004",
        ("UPDATE TBSOCCPT SET CPT_PERIMETRE = 'VIR', CPT_DERNIER = 4",)),
    Cas("compteur efface", "SOC-RG-13", "75004", ("DELETE FROM TBSOCCPT",)),
    Cas("envoi suivant", "SOC-RG-17", FAIT, (env(2),)),
    Cas("envoi deja pris", "SOC-RG-17", "23505", (env(1),)),
    Cas("envoi numero zero", "SOC-RG-17", "23513", (env(0),)),
    Cas("envoi recu sans empreinte", "SOC-RG-17", "23513", (env(2, empreinte="NULL"),)),
    Cas("envoi emis sans empreinte", "SOC-RG-17", FAIT, (env(1, "SOC", "NULL"),)),
    Cas("envoi de REF sans empreinte", "SOC-RG-17", FAIT, (env(1, "REF", "NULL"),)),
    Cas("passage a refaire", "SOC-RG-05", FAIT, (inv(1, 2),)),
    Cas("a refaire deux fois", "SOC-RG-05", "23505", (inv(3, 1),)),
    Cas("a refaire sans fin", "SOC-RG-05", "23503", (inv(2, 1),)),
    Cas("a refaire, passage inconnu", "SOC-RG-05", "23503", (inv(999, 2),)),
    Cas("a refaire par un passage inconnu", "SOC-RG-05", "23503", (inv(1, 999),)),
    Cas("a refaire par lui meme", "SOC-RG-05", "23513", (inv(1, 1),)),
    Cas("fin d un passage", "SOC-RG-19", FAIT, (fin(2, 12),)),
    Cas("code retour inconnu", "SOC-RG-19", "23513", (fin(2, 8),)),
    Cas("deux fins", "SOC-RG-19", "23505", (fin(1, 0),)),
    Cas("fin sans debut", "SOC-RG-19", "23503", (fin(999, 0),)),
    *(Cas(f"modifier {t}", "SOC-RG-20", "75001", (f"UPDATE TBSOC{t} SET {colonne}",)) for t, colonne in TRACES.items()),
    *(Cas(f"effacer {t}", "SOC-RG-20", "75001", (f"DELETE FROM TBSOC{t}",)) for t in TRACES),
]
# Lien vers un passage ou un parent absent, valeur hors bornes, clé en double : une ligne par contrainte.
LIENS = {
    "JOU": jou("2026-12-23", "2026-12-24"), "ACT": act(REF3, "AGT001", "A9"), "DEC": dec(REF2, "AGT001", "AGT002"),
    "ENV": env(2), "ECR": "INSERT INTO TBSOCECR VALUES ('JOURNEE',2,1)",
}
CAS_OUVERTE += [
    *(Cas(f"passage inconnu {t}", "SOC-RG-19", "23503", (re.sub(r"\b1(?=[,)][^,]*$)", "999", ordre),))
      for t, ordre in LIENS.items()),
    *(Cas(f"passage connu {t}", "SOC-RG-19", FAIT, (ordre,)) for t, ordre in LIENS.items()),
    Cas("passage inconnu REJ", "SOC-RG-19", "23503", ("INSERT INTO TBSOCREJ VALUES (999,'AGT001','A3','46')",)),
    Cas("detail sans demande", "SOC-RG-18", "23503",
        (f"INSERT INTO TBSOCDET VALUES ('{REF3}',1,'A','P','2026-12-28','5')",)),
    Cas("sens inconnu", "SOC-RG-18", "23513", (f"INSERT INTO TBSOCDET VALUES ('{REF1}',2,'Z','P','2026-12-28','5')",)),
    Cas("ligne zero", "SOC-RG-18", "23513", (f"INSERT INTO TBSOCDET VALUES ('{REF1}',0,'A','P','2026-12-28','5')",)),
    Cas("liste d un parametre inconnu", "SOC-RG-12", "23503", ("INSERT INTO TBSOCLIS VALUES ('INCONNU','A')",)),
    Cas("nombre lu negatif", "SOC-RG-19", "23513", ("INSERT INTO TBSOCFIN VALUES (2,CURRENT TIMESTAMP,0,-1,0)",)),
    Cas("envoi ecrit numero zero", "SOC-RG-17", "23513", ("INSERT INTO TBSOCECR VALUES ('JOURNEE',0,1)",)),
    Cas("passage en double", "SOC-RG-19", "23505", (pas("1"),)),
    Cas("detail en double", "SOC-RG-18", "23505",
        (f"INSERT INTO TBSOCDET VALUES ('{REF1}',1,'A','P','2026-12-28','5')",)),
    Cas("refus en double", "SOC-RG-18", "23505", ("INSERT INTO TBSOCREJ VALUES (2,'AGT001','A3','46')",)),
    Cas("parametre en double", "SOC-RG-12", "23505", ("INSERT INTO TBSOCPAR VALUES ('ESSAI-DELAI','T',NULL,NULL)",)),
    Cas("traitement en double", "SOC-RG-05", "23505", (att("2026-12-28", "PGFUTUR"),)),
    Cas("compteur en double", "SOC-RG-13", "23505", ("INSERT INTO TBSOCCPT VALUES ('SOC','2026-12-22',1)",)),
    Cas("envoi ecrit en double", "SOC-RG-17", "23505", ("INSERT INTO TBSOCECR VALUES ('JOURNEE',1,1)",)),
]
# Groupe des administrateurs de Db2, tel que chaque système l'installe.
ADMINISTRATEURS = "DB2ADMNS" if os.name == "nt" else "DB2IADM1"
EXECUTION = "SET SESSION AUTHORIZATION = 'SOCEXE'"
CAS_EXECUTION = [
    # Témoin : SOCEXE travaille bien, ses refus viennent donc des tables.
    Cas("SOCEXE travaille", "SOC-RG-20", FAIT, (EXECUTION, "VALUES CURRENT DATE")),
    *(Cas(f"SOCEXE {geste} {t}", "SOC-RG-20", "42501", (EXECUTION, ordre))
      for t in sorted(TABLES)
      for geste, ordre in (("lit", f"SELECT COUNT(*) FROM SOC.TBSOC{t}"), ("efface", f"DELETE FROM SOC.TBSOC{t}"))),
    *(Cas(f"SOCEXE modifie {t}", "SOC-RG-20", "42501", (EXECUTION, f"UPDATE SOC.TBSOC{t} SET {colonne}"))
      for t, colonne in TRACES.items()),
    Cas("SOCEXE ajoute", "SOC-RG-20", "42501", (EXECUTION, "INSERT INTO SOC.TBSOCCAL VALUES ('2026-12-30','O')")),
    Cas("SOCEXE vide une trace", "SOC-RG-20", "42501", (EXECUTION, "COMMIT", "TRUNCATE TABLE SOC.TBSOCDET IMMEDIATE")),
    Cas("SOCEXE retire un declencheur", "SOC-RG-20", "42501", (EXECUTION, "DROP TRIGGER SOC.TRSOCPA1")),
    Cas("SOCEXE cree une table", "SOC-RG-20", "42502", (EXECUTION, "CREATE TABLE SOC.TBSOCXXX (A INTEGER)")),
]


def ordres(*liste: str) -> str:
    return "".join(f"{ordre};\n" for ordre in liste)


def tenter(cas: list[Cas]) -> dict[str, str]:
    """Une seule session, chaque cas annulé avant le suivant."""
    texte = f"CONNECT TO {BASE};\n"
    for numero, c in enumerate(cas):
        texte += (f"ECHO ##PREPARER {numero};\nSET SESSION AUTHORIZATION = SYSTEM_USER;\nSET CURRENT SCHEMA = 'SOC';\n"
                  + ordres(*c.ordres[:-1])
                  + ordres(f"ECHO ##ESSAI {numero}", c.ordres[-1], f"ECHO ##FIN {numero}", "ROLLBACK"))
    _, sortie = outil.db2(texte, "+c")
    reponses = {}
    for numero, c in enumerate(cas):
        bloc = re.search(rf"##PREPARER {numero}\s(.*?)##ESSAI {numero}\s(.*?)##FIN {numero}\s", sortie, re.S)
        assert bloc, sortie[:2000]
        preparation, essai = (re.findall(r"SQLSTATE=(\w{5})", partie) for partie in bloc.groups())
        reponses[c.nom] = f"préparation refusée : {bloc[1]}" if preparation else "".join(essai) or FAIT
    return reponses


@pytest.fixture(scope="session")
def base():
    if os.environ.get("SOC_DB2") != "1":
        pytest.skip("Db2 non demandé (SOC_DB2=1)")
    outil.creer(BASE)
    try:
        # Sinon Db2 arrête et redémarre la base à chaque connexion : environ 4 secondes.
        outil.db2(f"ACTIVATE DATABASE {BASE};\n")
        assert outil.installer(BASE) == [chemin.name for _, chemin in outil.scripts()]
        yield BASE
    finally:
        code, sortie = outil.db2(f"DEACTIVATE DATABASE {BASE};\nDROP DATABASE {BASE};\n", "-s")
        assert code == 0, sortie


@pytest.fixture(scope="session")
def reponses(base) -> dict[str, str]:
    outil.executer(base, ordres("SET CURRENT SCHEMA = 'SOC'", *NEUVE, *REFAIRE, "COMMIT"))
    obtenues = tenter(CAS_NEUVE)
    outil.executer(base, ordres("SET CURRENT SCHEMA = 'SOC'", *OUVERTE, "COMMIT"))
    # Pour l'essai seulement : prendre l'identité de SOCEXE, et lui permettre d'envoyer du SQL libre.
    paquets = outil.lignes(base, "SELECT RTRIM(PKGSCHEMA) CONCAT '.' CONCAT RTRIM(PKGNAME) FROM SYSCAT.PACKAGES"
                                 " WHERE PKGSCHEMA = 'NULLID' AND PKGNAME LIKE 'SQLC2%'")
    outil.executer(base, ordres(f"GRANT SETSESSIONUSER ON USER SOCEXE TO GROUP {ADMINISTRATEURS}",
                                *(f"GRANT EXECUTE ON PACKAGE {p} TO USER SOCEXE" for p in paquets), "COMMIT"))
    return obtenues | tenter(CAS_OUVERTE) | tenter(CAS_EXECUTION)


def parametres(cas: list[Cas]):
    return [pytest.param(c, id=c.nom, marks=pytest.mark.regle(c.regle)) for c in cas]


@pytest.mark.parametrize("cas", parametres([*CAS_NEUVE, *CAS_OUVERTE, *CAS_EXECUTION]))
def test_barriere(reponses, cas):
    assert reponses[cas.nom] == cas.attendu


@pytest.mark.regle("SOC-RG-20")
def test_droits_du_catalogue(base):
    """Ni SOCEXE ni PUBLIC n'ont de droit direct sur une table, un schéma ou une séquence du socle."""
    for vue, schema in (("TABAUTH", "TABSCHEMA"), ("SCHEMAAUTH", "SCHEMANAME"), ("SEQUENCEAUTH", "SEQSCHEMA"),
                        ("COLAUTH", "TABSCHEMA")):
        assert outil.lignes(base, f"SELECT GRANTEE FROM SYSCAT.{vue} WHERE {schema} = 'SOC'"
                                  " AND GRANTEE IN ('SOCEXE', 'PUBLIC')") == [], vue
    assert outil.lignes(base, "SELECT GRANTEE FROM SYSCAT.DBAUTH WHERE GRANTEE = 'PUBLIC'") == []
    assert outil.lignes(base, "SELECT CONNECTAUTH CONCAT DBADMAUTH CONCAT DATAACCESSAUTH CONCAT CREATETABAUTH CONCAT"
                              " BINDADDAUTH CONCAT IMPLSCHEMAAUTH FROM SYSCAT.DBAUTH"
                              " WHERE GRANTEE = 'SOCEXE'") == ["YNNNNN"]


@pytest.mark.regle("SOC-RG-20")
def test_tables_et_declencheurs_installes(base):
    tables = outil.lignes(base, "SELECT TABNAME FROM SYSCAT.TABLES WHERE TABSCHEMA = 'SOC'")
    assert tables == sorted(f"TBSOC{t}" for t in TABLES)
    attendus = {f"TBSOC{t} {e}" for t in TRACES for e in "DU"} | {
        *(f"TBSOC{t} {e}" for t in ("CAL", "VAL", "ATT", "COU") for e in "DIU"),
        "TBSOCJOU I", "TBSOCCPT D", "TBSOCCPT U"}
    assert set(outil.lignes(base, "SELECT RTRIM(TABNAME) CONCAT ' ' CONCAT TRIGEVENT FROM SYSCAT.TRIGGERS"
                                  " WHERE TRIGSCHEMA = 'SOC' AND VALID = 'Y'")) == attendus


@pytest.mark.technique("Installation : conception du socle, C-09 et C-10")
def test_reglages_de_la_base(base):
    reglages = outil.lignes(base, "SELECT RTRIM(NAME) CONCAT '=' CONCAT RTRIM(VALUE) FROM SYSIBMADM.DBCFG"
                                  " WHERE NAME IN ('codepage', 'locktimeout')")
    assert reglages == ["codepage=923", "locktimeout=30"]


@pytest.mark.technique("Installation : un script n'est appliqué qu'une fois, en entier ou pas du tout")
def test_installation_rejouee_et_interrompue(base, tmp_path):
    assert outil.installer(base) == []
    for _, chemin in outil.scripts():
        (tmp_path / chemin.name).write_bytes(chemin.read_bytes())
    suivant = len(outil.scripts()) + 1
    (tmp_path / f"SOC{suivant:03}-essai.sql").write_text(
        "CREATE TABLE SOC.TBSOCXXX (XXX_A INTEGER);\nCREATE TABLE SOC.TBSOCCAL (A INTEGER);\n")
    with pytest.raises(outil.ErreurBase, match="42710"):
        outil.installer(base, tmp_path)
    assert outil.lignes(base, "SELECT TABNAME FROM SYSCAT.TABLES WHERE TABNAME = 'TBSOCXXX'") == []
    assert len(outil.deja_appliques(base)) == suivant - 1


@pytest.mark.technique("Une base absente est refusée, jamais remplacée par la base par défaut (C-11)")
def test_base_absente(base):
    with pytest.raises(outil.ErreurBase, match="SQL1531N|SQL1013N"):
        outil.executer("SOCNEANT", "VALUES CURRENT SERVER;")


@pytest.mark.regle("SOC-RG-08")
def test_definition_de_cal_jours_mini(base):
    assert outil.lignes(base, "SELECT RTRIM(PAR_CODE) CONCAT ' ' CONCAT PAR_TYPE CONCAT ' ' CONCAT PAR_MINI CONCAT ' '"
                              " CONCAT PAR_MAXI FROM SOC.TBSOCPAR WHERE PAR_CODE = 'CAL-JOURS-MINI'"
                        ) == ["CAL-JOURS-MINI N 366 3650"]


MODULE_REF = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. DAREFXXX.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
           EXEC SQL INCLUDE SQLCA END-EXEC.
           EXEC SQL BEGIN DECLARE SECTION END-EXEC.
       01  H-XXX-A              PIC S9(9) COMP-5.
           EXEC SQL END DECLARE SECTION END-EXEC.
       PROCEDURE DIVISION.
           EXEC SQL
              SELECT COUNT(*) INTO :H-XXX-A FROM TBREFXXX
           END-EXEC
           GOBACK.
"""


@pytest.mark.technique("Une base 0.1.0 déjà remplie reçoit les nouveaux scripts, sans rien perdre")
def test_mise_a_jour_d_une_base_0_1_0(base, tmp_path):
    ancienne, neuve, modules = (tmp_path / nom for nom in ("ancienne", "neuve", "modules"))
    for dossier in (ancienne, neuve, modules):
        dossier.mkdir()
    tous = outil.scripts()
    for numero, chemin in tous:
        for dossier in (ancienne, neuve) if numero <= 4 else (neuve,):
            (dossier / chemin.name).write_bytes(chemin.read_bytes())
    maj = "SOCMAJ"
    outil.creer(maj)
    try:
        outil.db2(f"ACTIVATE DATABASE {maj};\n")
        assert len(outil.installer(maj, ancienne)) == 4
        outil.executer(maj, ordres("SET CURRENT SCHEMA = 'SOC'", *NEUVE, *OUVERTE, env(1, "SOC", "NULL"), "COMMIT"))
        with pytest.raises(outil.ErreurBase, match="23513"):
            outil.executer(maj, ordres("SET CURRENT SCHEMA = 'SOC'", env(1, "REF", "NULL")))

        def contenu() -> str:
            anciennes = sorted(TABLES - {"INV", "VER"})
            return outil.executer(maj, "".join(f"SELECT * FROM SOC.TBSOC{t} ORDER BY 1, 2;\n" for t in anciennes))

        avant = contenu()
        assert outil.installer(maj) == [chemin.name for _, chemin in tous[4:]] != []
        assert contenu() == avant and avant.count(REF1) > 4
        assert outil.installer(maj) == []
        outil.executer(maj, ordres("SET CURRENT SCHEMA = 'SOC'", env(1, "REF", "NULL"), *REFAIRE))

        # Un autre périmètre : son nom passe avant SOC dans l'alphabet, mais son numéro est le dernier.
        suivant = f"REF{len(tous) + 1:03}-essai.sql"
        (neuve / suivant).write_text("CREATE TABLE REF.TBREFXXX (XXX_A INTEGER);\n", encoding="ascii")
        assert (outil.installer(maj, neuve), outil.installer(maj, neuve)) == ([suivant], [])
        assert outil.deja_appliques(maj) == [*(chemin.name for _, chemin in tous), suivant]

        # Son module est lié à son schéma, et SOCEXE peut l'exécuter.
        (modules / "DAREFXXX.sqb").write_text(MODULE_REF, encoding="ascii")
        assert acces.precompiler(maj, tmp_path, modules) == ["DAREFXXX"]
        assert outil.lignes(maj, "SELECT RTRIM(P.PKGSCHEMA) CONCAT ' ' CONCAT RTRIM(P.DEFAULT_SCHEMA) CONCAT ' '"
                                 " CONCAT RTRIM(A.GRANTEE) CONCAT ' ' CONCAT A.EXECUTEAUTH FROM SYSCAT.PACKAGES P"
                                 " JOIN SYSCAT.PACKAGEAUTH A ON A.PKGSCHEMA = P.PKGSCHEMA AND A.PKGNAME = P.PKGNAME"
                                 " WHERE P.PKGNAME = 'DAREFXXX' AND A.GRANTEE = 'SOCEXE'") == ["REF REF SOCEXE Y"]
    finally:
        code, sortie = outil.db2(f"DEACTIVATE DATABASE {maj};\nDROP DATABASE {maj};\n", "-s")
        assert code == 0, sortie
