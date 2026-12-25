"""Modules d'accès, essayés sur une vraie base Db2 (SOC_DB2=1).

Une base jetable reçoit les données de test_base.py : journée du 23/12/2026
ouverte, 22/12 fermée. Chaque test est annulé, sauf les derniers, simultanés.
"""

import hashlib
import os
import random
import time
from datetime import date, timedelta

import pytest

import acces
import base as outil
from pilote import appeler
from pilote_acces import Session
from test_base import NEUVE, OUVERTE, REF1, REF2, REF3, REFAIRE, TABLES, ordres

BASE = "SOCACCES"
JOUR, DEMAIN = "20261223", "20261224"


@pytest.fixture(scope="module")
def pilote(tmp_path_factory):
    if os.environ.get("SOC_DB2") != "1":
        pytest.skip("Db2 non demandé (SOC_DB2=1)")
    outil.creer(BASE)
    try:
        # Un verrou attendu 3 secondes au lieu de 30 : le cas est essayé sans ralentir les tests.
        outil.db2(f"UPDATE DB CFG FOR {BASE} USING LOCKTIMEOUT 3;\nACTIVATE DATABASE {BASE};\n")
        outil.installer(BASE)
        executable = acces.construire(BASE, tmp_path_factory.mktemp("acces"))
        outil.executer(BASE, ordres("SET CURRENT SCHEMA = 'SOC'", *NEUVE, *REFAIRE, *OUVERTE, "COMMIT"))
        yield executable
    finally:
        code, sortie = outil.db2(f"DEACTIVATE DATABASE {BASE};\nDROP DATABASE {BASE};\n", "-s")
        assert code == 0, sortie


@pytest.fixture(scope="module")
def jouer(pilote):
    return lambda *appels: Session(pilote, BASE, *appels).resultats()


# --- Sous-programmes communs aux modules, sans Db2


@pytest.mark.technique(
    "SPSOCSQL : tout ce qui n'est pas prévu est une erreur, avertissement compris (spécification, 12)"
)
def test_compte_rendu_sql():
    cas = [
        ("+000000000", "00000", "00"),
        ("+000000100", "02000", "04"),
        ("-000000803", "23505", "08"),
        ("+000000000", "01004", "12"),
        ("+000000000", "01517", "12"),
        ("+000000000", "     ", "12"),
        ("+000000098", "01568", "12"),
        ("+000000803", "01504", "12"),
        ("-000000100", "42603", "12"),
        ("-000000911", "40001", "12"),
        ("-000000530", "23503", "12"),
        ("-000001024", "08003", "12"),
    ]
    assert appeler([f"SQL99{code}{etat}" for code, etat, _ in cas]) == [rc for *_, rc in cas]


@pytest.mark.technique("SPSOCISO : une date change d'écriture sans être interprétée ; absente, elle reste absente")
def test_dates_de_db2():
    lignes = [
        f"ISO{fonction}{courte:8}{longue:10}"
        for fonction, courte, longue in (
            ("A", "20261224", "XXXXXXXXXX"),
            ("A", "", "2026-12-24"),
            ("A", "2026", ""),
            ("R", "XXXXXXXX", "2026-12-24"),
            ("R", "20261224", ""),
            ("?", "20261224", "2026-12-24"),
        )
    ]
    vide = " " * 18 + "."
    assert appeler(lignes) == ["202612242026-12-24.", vide, "2026    2026-  -  .", "202612242026-12-24.", vide, vide]


def rcs(rendus: list[dict]) -> list[str]:
    return [r["rc"] for r in rendus if r]


# --- Connexion et transaction


@pytest.mark.technique("DASOCCNX : base, version et caractères vérifiés à la connexion (C-09, C-11)")
def test_connexion(pilote):
    rendu = Session(pilote, BASE).tout()[0]
    assert (rendu["rc"], rendu["code"], int(rendu["VERSION"]), rendu["MOTIF"]) == ("00", 0, len(outil.scripts()), "")


@pytest.mark.technique("DASOCCNX : un compte refusé est une erreur, et le mot de passe ne reste pas en mémoire")
def test_compte_refuse(pilote):
    faux = {"BASE": BASE, "COMPTE": "SOCFAUX", "MOT_DE_PASSE": "ESSAI"}
    rendus = Session(pilote, BASE, ("CNX", "D"), ("CNX", "C", faux), ("CAL", "L", {"DATE": JOUR})).tout()
    assert (rendus[2]["rc"], rendus[2]["code"], rendus[2]["MOT-DE-PASSE"]) == ("12", -30082, "")
    assert rendus[3]["rc"] == "12"


@pytest.mark.technique("DASOCCNX : une base absente n'est jamais remplacée par une autre (C-11)")
def test_base_absente(pilote):
    rendu = Session(pilote, "SOCNEANT", ("CAL", "L", {"DATE": JOUR})).tout()
    assert rendu[0]["rc"] == rendu[1]["rc"] == "12" and rendu[0]["code"] < 0 and rendu[1]["code"] < 0


@pytest.mark.technique("DASOCCNX : un poste mal réglé changerait les accents en silence (C-09)")
def test_autres_caracteres(pilote):
    rendu = Session(pilote, BASE, ("CAL", "L", {"DATE": JOUR}), page="850").tout()
    assert (rendu[0]["rc"], rendu[0]["MOTIF"]) == ("12", "C")
    assert rendu[1]["rc"] == "12", "la connexion refusée doit être fermée"


@pytest.mark.technique("DASOCCNX : une base d'une autre version est refusée")
def test_autre_version(pilote):
    suivante = len(outil.scripts()) + 1
    outil.executer(BASE, ordres(f"INSERT INTO SOC.TBSOCVER VALUES ({suivante}, 'essai', CURRENT TIMESTAMP)", "COMMIT"))
    try:
        rendu = Session(pilote, BASE, ("CAL", "L", {"DATE": JOUR})).tout()
    finally:
        outil.executer(BASE, ordres(f"DELETE FROM SOC.TBSOCVER WHERE VER_NUMERO = {suivante}", "COMMIT"))
    assert (rendu[0]["rc"], rendu[0]["MOTIF"], int(rendu[0]["VERSION"])) == ("12", "V", suivante)
    assert rendu[1]["rc"] == "12"


@pytest.mark.regle("SOC-RG-04")
def test_valider_annuler_et_se_deconnecter(pilote, jouer):
    """Seul un ordre validé reste. Se déconnecter n'est pas valider. Ensuite, aucun ordre ne passe."""
    appels = [("CAL", "A", {"DATE": f"2027010{n + 1}", "OUVRE": "N"}) for n in range(3)]
    rendus = Session(
        pilote,
        BASE,
        appels[0],
        ("CNX", "V"),
        appels[1],
        ("CNX", "A"),
        appels[2],
        ("CNX", "D"),
        ("CAL", "L", {"DATE": JOUR}),
    ).tout()[1:-2]
    assert rcs(rendus) == ["00"] * 6 + ["12"]
    assert rcs(jouer(*(("CAL", "L", {"DATE": f"2027010{n}"}) for n in (1, 2, 3)))) == ["00", "04", "04"]


@pytest.mark.regle("SOC-RG-07")
def test_essayer_puis_defaire(jouer):
    """Revenir au repère défait ce qui suit le repère, et rien d'autre. Sans repère, c'est une erreur."""
    avant, apres = {"DATE": "20270201"}, {"DATE": "20270202"}
    rendus = jouer(
        ("CAL", "A", {**avant, "OUVRE": "O"}),
        ("CNX", "P"),
        ("CAL", "A", {**apres, "OUVRE": "O"}),
        ("CAL", "L", apres),
        ("CNX", "R"),
        ("CAL", "L", avant),
        ("CAL", "L", apres),
    )
    assert rcs(rendus) == ["00"] * 6 + ["04"]
    assert rcs(jouer(("CNX", "R"))) == ["12"]


@pytest.mark.technique("Une fonction inconnue est refusée par chaque module, sans toucher à la base")
def test_fonction_inconnue(jouer):
    rendus = jouer(*((objet, "?") for objet in ("CNX", "PAS", "JOU", "CAL", "PAR", "ATT", "ACT", "ENV")))
    assert {(r["rc"], r["code"], r["etat"]) for r in rendus} == {("12", 0, "")}


# --- Calendrier


@pytest.mark.regle("SOC-RG-02", "SOC-RG-07")
def test_chercher_un_jour(jouer):
    cas = [
        ("L", "20261225", "00", "20261225", "N"),
        ("L", "20201225", "04", "", ""),
        ("S", "20261223", "00", "20261224", "O"),
        ("S", "20261224", "00", "20261228", "O"),
        ("S", "20261229", "04", "", ""),
        ("P", "20261228", "00", "20261224", "O"),
        ("P", "20261221", "04", "", ""),
        ("N", "20261224", "00", "20261225", "N"),
        ("N", "00010101", "00", "20261221", "O"),
    ]
    rendus = jouer(*(("CAL", fonction, {"DATE": jour}) for fonction, jour, *_ in cas))
    assert [(r["rc"], r["TROUVEE"], r["OUVRE"]) for r in rendus] == [tuple(c[2:]) for c in cas]


@pytest.mark.regle("SOC-RG-08")
def test_dernier_jour_connu(jouer):
    assert jouer(("CAL", "A", {"DATE": "20300101", "OUVRE": "N"}), ("CAL", "D"))[1]["TROUVEE"] == "20300101"


@pytest.mark.regle("SOC-RG-09")
def test_poser_un_jour(jouer):
    rendus = jouer(
        ("CAL", "A", {"DATE": "20261229", "OUVRE": "N"}),
        ("CAL", "L", {"DATE": "20261229"}),
        ("CAL", "A", {"DATE": "20301231", "OUVRE": "O"}),
        ("CAL", "L", {"DATE": "20301231"}),
        ("CAL", "A", {"DATE": JOUR, "OUVRE": "N"}),
        ("CAL", "A", {"DATE": "20201231", "OUVRE": "O"}),
        ("CAL", "A", {"DATE": "20270230", "OUVRE": "O"}),
        ("CAL", "A", {"DATE": "20270201", "OUVRE": "X"}),
    )
    assert [(r["rc"], r["etat"]) for r in rendus[4:]] == [
        ("12", "75002"),
        ("12", "75002"),
        ("12", "22007"),
        ("12", "23513"),
    ]
    assert [r["OUVRE"] for r in rendus[:4]] == ["N", "N", "O", "O"] and rcs(rendus[:4]) == ["00"] * 4


# --- Journée


@pytest.mark.regle("SOC-RG-01", "SOC-RG-03", "SOC-RG-06")
def test_lire_la_journee(jouer):
    rendus = jouer(
        ("JOU", "L"), ("JOU", "R"), ("JOU", "V"), ("JOU", "F", {"DATE": "20261222"}), ("JOU", "F", {"DATE": JOUR})
    )
    assert [(r["rc"], r["DATE"]) for r in rendus[:3]] == [("00", JOUR)] * 3
    assert (rendus[3]["rc"], rendus[3]["SUIVANTE"], rendus[4]["rc"]) == ("00", JOUR, "04")


@pytest.mark.regle("SOC-RG-02", "SOC-RG-04")
def test_avancer(jouer):
    def avancer(date, suivante):
        return ("JOU", "A", {"DATE": date, "SUIVANTE": suivante, "PASSAGE": 1})

    rendus = jouer(avancer(JOUR, DEMAIN), ("JOU", "L"), ("JOU", "F", {"DATE": JOUR}))
    assert (rcs(rendus), rendus[1]["DATE"], rendus[2]["SUIVANTE"]) == (["00"] * 3, DEMAIN, DEMAIN)
    for fermee, suivante, etat in (
        (JOUR, "20261228", "75003"),
        (DEMAIN, "20261228", "75003"),
        ("20261222", JOUR, "75003"),
        (JOUR, "20261225", "75003"),
    ):
        assert jouer(avancer(fermee, suivante))[0]["etat"] == etat
    assert jouer(("JOU", "L"))[0]["DATE"] == JOUR


@pytest.mark.regle("SOC-RG-01")
def test_ouvrir_deux_fois(jouer):
    assert jouer(("JOU", "O", {"DATE": DEMAIN, "PASSAGE": 1}))[0]["rc"] == "08"


# --- Passages


@pytest.mark.regle("SOC-RG-19")
def test_debut_et_fin_d_un_passage(jouer):
    debut = {"TRAIT": "PGSOCFER", "VERSION": "00.01.00"}
    rendus = jouer(("PAS", "D", debut), ("PAS", "D", debut), ("CNX", "V"))
    numeros = [int(r["NUMERO"]) for r in rendus[:2]]
    assert rcs(rendus) == ["00"] * 3 and numeros[1] > numeros[0] > 2 and rendus[0]["DATE"] == JOUR
    fin = ("PAS", "F", {"NUMERO": numeros[0], "CODE": 4, "LUS": 10**17, "ECRITS": 3})
    inconnu = ("PAS", "F", {"NUMERO": 10**17, "CODE": 0, "LUS": 0, "ECRITS": 0})
    assert [(r["rc"], r["etat"]) for r in jouer(fin, fin, inconnu)] == [
        ("00", "00000"),
        ("08", "23505"),
        ("12", "23503"),
    ]
    assert outil.lignes(
        BASE,
        "SELECT RTRIM(PAS_TRAIT) CONCAT PAS_VERSION CONCAT CHAR(PAS_DATE, ISO) FROM SOC.TBSOCPAS"
        f" WHERE PAS_NUMERO = {numeros[0]}",
    ) == ["PGSOCFER00.01.00   2026-12-23"]


@pytest.mark.regle("SOC-RG-05")
@pytest.mark.parametrize(
    ("codes", "motif"),
    [
        ([], "A"),
        ([0], ""),
        ([4], ""),
        ([12], "E"),
        ([16], "E"),
        ([None], "S"),
        ([12, 4], ""),
        ([0, 12], "E"),
        ([None, 0], ""),
        ([0, None], "S"),
    ],
)
def test_un_traitement_attendu(jouer, codes, motif):
    """Le dernier passage du jour compte seul. PGFINI et PGFUTUR ne sont pas attendus ce jour-là."""
    # Les numéros viennent de la séquence : un premier passage annulé les fait connaître.
    premier = int(jouer(("PAS", "D", {"TRAIT": "ESSAI", "VERSION": "0"}))[0]["NUMERO"]) + 1
    appels = []
    for numero, code in enumerate(codes, premier):
        appels.append(("PAS", "D", {"TRAIT": "PGVIRIMP", "VERSION": "0"}))
        if code is not None:
            appels.append(("PAS", "F", {"NUMERO": numero, "CODE": code, "LUS": 0, "ECRITS": 0}))
    rendus = jouer(*appels, ("PAS", "M", {"DATE": JOUR}))
    assert set(rcs(rendus[:-1])) <= {"00"}
    dernier = rendus[-1]
    assert (dernier["rc"], dernier["TRAIT"], dernier["MOTIF"]) == (
        ("00", "PGVIRIMP", motif) if motif else ("04", "", "")
    )
    if motif == "E":
        assert int(dernier["CODE"]) == codes[-1]
    # Un passage réussi un jour ne vaut rien pour un autre jour.
    autre_jour = jouer(*appels, ("PAS", "M", {"DATE": "20261228", "TRAIT": "PGFUTUR"}))[-1] if codes == [0] else None
    assert autre_jour is None or (autre_jour["TRAIT"], autre_jour["MOTIF"]) == ("PGVIRIMP", "A")


@pytest.mark.regle("SOC-RG-05")
@pytest.mark.parametrize(
    ("codes", "rendu", "motif"),
    [
        ([], "04", "A"),
        ([0], "00", "R"),
        ([4], "00", "R"),
        ([12], "04", "E"),
        ([None], "04", "S"),
        ([0, 12], "00", "E"),
        ([0, None], "00", "S"),
        ([12, 4], "00", "R"),
    ],
)
def test_rendre_un_passage_a_refaire(jouer, codes, rendu, motif):
    """Le dernier passage réussi du jour est marqué, une seule fois. Un nouveau passage réussi suffit ensuite."""
    premier = int(jouer(("PAS", "D", {"TRAIT": "ESSAI", "VERSION": "0"}))[0]["NUMERO"]) + 1

    def passage(numero, code):
        debut = ("PAS", "D", {"TRAIT": "PGVIRIMP", "VERSION": "0"})
        fin = ("PAS", "F", {"NUMERO": numero, "CODE": code or 0, "LUS": 0, "ECRITS": 0})
        return [debut] if code is None else [debut, fin]

    refaire, manquant = ("PAS", "I", {"TRAIT": "PGVIRIMP", "NUMERO": 1}), ("PAS", "M", {"DATE": JOUR})
    passages = [appel for numero, code in enumerate(codes, premier) for appel in passage(numero, code)]
    suite = passage(premier + len(codes), 0)
    rendus = jouer(*passages, refaire, manquant, refaire, *suite, manquant)[len(passages) :]
    assert rcs(rendus) == [rendu, "00", "04", "00", "00", "04"]
    assert (rendus[1]["TRAIT"], rendus[1]["MOTIF"]) == ("PGVIRIMP", motif)
    if codes:
        assert int(rendus[1]["NUMERO"]) == premier + len(codes) - 1


@pytest.mark.regle("SOC-RG-05")
def test_le_passage_marque_est_le_dernier_reussi(pilote, jouer):
    """Réussi, réussi, puis en échec : le deuxième est marqué. Un autre traitement n'est pas touché."""
    debut = {"TRAIT": "PGREFAIR", "VERSION": "0"}
    rendus = jouer(*[("PAS", "D", debut)] * 3, ("PAS", "D", {**debut, "TRAIT": "PGTEMOIN"}), ("CNX", "V"))
    numeros = [int(r["NUMERO"]) for r in rendus[:4]]
    fins = [
        ("PAS", "F", {"NUMERO": n, "CODE": c, "LUS": 0, "ECRITS": 0})
        for n, c in zip(numeros, (0, 0, 12, 0), strict=True)
    ]
    assert rcs(jouer(*fins, ("PAS", "I", {"TRAIT": "PGREFAIR", "NUMERO": 1}), ("CNX", "V"))) == ["00"] * 6
    marques = f"SELECT CHAR(INV_NUMERO) CONCAT CHAR(INV_PASSAGE) FROM SOC.TBSOCINV WHERE INV_NUMERO >= {numeros[0]}"
    assert [ligne.split() for ligne in outil.lignes(BASE, marques)] == [[str(numeros[1]), "1"]]
    # Le passage d'un jour fermé ne change plus.
    hier = ("JOU", "A", {"DATE": JOUR, "SUIVANTE": DEMAIN, "PASSAGE": 1})
    assert rcs(jouer(hier, ("PAS", "I", {"TRAIT": "PGTEMOIN", "NUMERO": 1}))) == ["00", "04"]


@pytest.mark.regle("SOC-RG-05")
def test_traitements_manquants_l_un_apres_l_autre(jouer):
    """Bornes comprises : premier jour, dernier jour. Un passage d'un autre jour ne compte pas."""
    noms = []
    for jour in ("20261130", "20261222", JOUR, "20261228"):
        trait, trouves = "", []
        while (rendu := jouer(("PAS", "M", {"DATE": jour, "TRAIT": trait}))[0])["rc"] == "00":
            trait = rendu["TRAIT"]
            trouves.append(trait)
        assert rendu["rc"] == "04"
        noms.append(trouves)
    assert noms == [[], ["PGFINI", "PGVIRIMP"], ["PGVIRIMP"], ["PGFUTUR", "PGVIRIMP"]]


@pytest.mark.regle("SOC-RG-05")
def test_changer_un_traitement_attendu(jouer):
    rendus = jouer(
        ("ATT", "A", {"TRAIT": "PGNEUF", "DEBUT": DEMAIN, "ACTION": REF1}),
        ("ATT", "L", {"TRAIT": "PGNEUF"}),
        ("ATT", "F", {"TRAIT": "PGNEUF", "DEBUT": DEMAIN, "FIN": "20261228"}),
        ("ATT", "L", {"TRAIT": "PGNEUF"}),
        ("ATT", "A", {"TRAIT": "PGNEUF", "DEBUT": DEMAIN, "ACTION": REF1}),
        ("ATT", "A", {"TRAIT": "PGNEUF", "DEBUT": "20261229", "ACTION": REF1}),
        ("ATT", "L", {"TRAIT": "PGNEUF"}),
        ("ATT", "F", {"TRAIT": "INCONNU", "DEBUT": DEMAIN, "FIN": DEMAIN}),
        ("ATT", "L", {"TRAIT": "INCONNU"}),
    )
    assert rcs(rendus) == ["00", "00", "00", "00", "08", "00", "00", "04", "04"]
    assert [(rendus[i]["DEBUT"], rendus[i]["FIN"]) for i in (1, 3, 6)] == [
        (DEMAIN, ""),
        (DEMAIN, "20261228"),
        ("20261229", ""),
    ]
    assert rendus[1]["ACTION"] == REF1
    refus = [
        ("ATT", "A", {"TRAIT": "PGNEUF", "DEBUT": JOUR, "ACTION": REF1}),
        ("ATT", "A", {"TRAIT": "PGNEUF", "DEBUT": DEMAIN, "ACTION": REF2}),
        ("ATT", "F", {"TRAIT": "PGVIRIMP", "DEBUT": "20261201", "FIN": "20261222"}),
    ]
    assert [r["etat"] for r in jouer(*refus)] == ["75002", "23503", "75002"]


# --- Paramètres


@pytest.mark.regle("SOC-RG-05")
def test_finir_une_periode_ne_touche_pas_l_autre(jouer):
    premiere, seconde = ({"TRAIT": "PGNEUF", "DEBUT": debut} for debut in (DEMAIN, "20261229"))
    rendus = jouer(
        ("ATT", "A", {**premiere, "ACTION": REF1}),
        ("ATT", "A", {**seconde, "ACTION": REF1}),
        ("ATT", "F", {**premiere, "FIN": "20261230"}),
        ("ATT", "L", {"TRAIT": "PGNEUF"}),
    )
    assert (rcs(rendus), rendus[3]["DEBUT"], rendus[3]["FIN"]) == (["00"] * 4, "20261229", "")


@pytest.mark.regle("SOC-RG-10")
def test_valeur_en_vigueur(jouer):
    def ajouter(jour, valeur):
        return ("PAR", "A", {"CODE": "ESSAI-DELAI", "DATE": jour, "VALEUR": valeur, "ACTION": REF1})

    lire = [
        ("PAR", "V", {"CODE": code, "DATE": jour})
        for code, jour in (
            ("ESSAI-DELAI", "20261130"),
            ("ESSAI-DELAI", "20261201"),
            ("ESSAI-DELAI", "20261222"),
            ("ESSAI-DELAI", "20270109"),
            ("ESSAI-DELAI", "20270110"),
            ("ESSAI-DELAI", "99991231"),
            ("CAL-JOURS-MINI", "99991231"),
        )
    ]
    rendus = jouer(ajouter("20270110", "60"), ajouter("20270111", "é€"), *lire)[2:]
    assert [(r["rc"], r["EFFET"], r["VALEUR"]) for r in rendus] == [
        ("04", "", ""),
        ("00", "20261201", "5"),
        ("00", "20261201", "5"),
        ("00", "20261228", "5"),
        ("00", "20270110", "60"),
        ("00", "20270111", "é€"),
        ("04", "", ""),
    ]


@pytest.mark.regle("SOC-RG-10")
def test_une_seule_valeur_a_toute_date(jouer):
    """Propriété : la réponse de la base est celle d'un calcul indépendant, pour 60 dates tirées au hasard."""
    hasard = random.Random(20261224)
    jours = [(date(2027, 1, 1) + timedelta(n)).strftime("%Y%m%d") for n in range(400)]
    effets = {jour: str(hasard.randint(1, 999)) for jour in hasard.sample(jours, 25)}
    connus = effets | {"20261201": "5", JOUR: "5", "20261228": "5"}
    lus = hasard.sample(jours, 60)
    rendus = jouer(
        *(("PAR", "A", {"CODE": "ESSAI-DELAI", "DATE": j, "VALEUR": v, "ACTION": REF1}) for j, v in effets.items()),
        *(("PAR", "V", {"CODE": "ESSAI-DELAI", "DATE": jour}) for jour in lus),
    )
    attendus = [max(effet for effet in connus if effet <= jour) for jour in lus]
    assert set(rcs(rendus)) == {"00"}
    assert [(r["EFFET"], r["VALEUR"]) for r in rendus[25:]] == [(effet, connus[effet]) for effet in attendus]


@pytest.mark.regle("SOC-RG-11")
def test_ajouter_et_annuler_une_valeur(jouer):
    def valeur(fonction, jour, action=REF1, code="ESSAI-DELAI"):
        return ("PAR", fonction, {"CODE": code, "DATE": jour, "VALEUR": "7", "ACTION": action})

    assert rcs(jouer(valeur("A", DEMAIN), valeur("X", DEMAIN), valeur("X", DEMAIN))) == ["00", "00", "04"]
    rendus = jouer(
        valeur("A", "20261228"),
        valeur("A", JOUR),
        valeur("X", JOUR),
        valeur("A", DEMAIN, REF2),
        valeur("A", DEMAIN, code="INCONNU"),
    )
    assert [(r["rc"], r["etat"]) for r in rendus] == [
        ("08", "23505"),
        ("12", "75002"),
        ("12", "75002"),
        ("12", "23503"),
        ("12", "23503"),
    ]


@pytest.mark.regle("SOC-RG-12")
def test_definition_et_liste(jouer, pilote):
    outil.executer(
        BASE,
        ordres(
            "INSERT INTO SOC.TBSOCPAR VALUES ('ESSAI-TEXTE','T',NULL,NULL)",
            "INSERT INTO SOC.TBSOCLIS VALUES ('ESSAI-TEXTE','OUI')",
            "COMMIT",
        ),
    )
    rendus = jouer(
        *(("PAR", "D", {"CODE": code}) for code in ("CAL-JOURS-MINI", "ESSAI-TEXTE", "INCONNU")),
        *(("PAR", "T", {"CODE": "ESSAI-TEXTE", "VALEUR": valeur}) for valeur in ("OUI", "NON", "OU", "oui")),
    )
    assert [(r["rc"], r["TYPE"], r["MINI"], r["MAXI"]) for r in rendus[:3]] == [
        ("00", "N", "366", "3650"),
        ("00", "T", "", ""),
        ("04", "", "", ""),
    ]
    assert rcs(rendus[3:]) == ["00", "04", "04", "04"]


# --- Actions


@pytest.mark.regle("SOC-RG-14")
def test_enregistrer_et_retrouver_une_demande(jouer):
    demande = {"REF": REF3, "TYPE": "PAR", "AGENT": "AGT003", "CLE": "A1", "PASSAGE": 1}
    detail = {"REF": REF3, "SENS": "A", "OBJET": "ESSAI-DELAI", "DATE": DEMAIN}
    rendus = jouer(
        ("ACT", "D", demande),
        ("ACT", "T", {**detail, "LIGNE": 2, "VALEUR": "8"}),
        ("ACT", "T", {**detail, "LIGNE": 1, "VALEUR": "é" * 50}),
        ("ACT", "L", {"REF": REF3}),
        ("ACT", "C", {"AGENT": "AGT003", "CLE": "A1"}),
        ("ACT", "S", {"REF": REF3, "LIGNE": 0}),
        ("ACT", "S", {"REF": REF3, "LIGNE": 1}),
        ("ACT", "S", {"REF": REF3, "LIGNE": 2}),
        ("ACT", "D", demande),
        ("ACT", "C", {"AGENT": "AGT003", "CLE": "a1"}),
        ("ACT", "L", {"REF": "X"}),
    )
    assert rcs(rendus) == ["00"] * 7 + ["04", "08", "04", "04"]
    for rendu in rendus[3:5]:
        assert [rendu[z] for z in ("REF", "TYPE", "AGENT", "CLE", "VALIDEUR")] == [REF3, "PAR", "AGT003", "A1", ""]
    assert [(int(r["LIGNE"]), r["SENS"], r["OBJET"], r["DATE"], r["VALEUR"]) for r in rendus[5:7]] == [
        (1, "A", "ESSAI-DELAI", DEMAIN, "é" * 50),
        (2, "A", "ESSAI-DELAI", DEMAIN, "8"),
    ]


@pytest.mark.regle("SOC-RG-18")
def test_enregistrer_une_validation(jouer):
    def valider(ref, demandeur, valideur, cle="V9"):
        return ("ACT", "V", {"REF": ref, "AGENT": demandeur, "VALIDEUR": valideur, "CLE": cle, "PASSAGE": 1})

    rendus = jouer(
        valider(REF2, "AGT001", "AGT003"),
        ("ACT", "L", {"REF": REF2}),
        ("ACT", "K", {"VALIDEUR": "AGT003", "CLE": "V9"}),
        ("ACT", "K", {"VALIDEUR": "AGT001", "CLE": "V9"}),
    )
    assert (rcs(rendus), rendus[1]["VALIDEUR"], rendus[2]["REF"]) == (["00", "00", "00", "04"], "AGT003", REF2)
    refus = jouer(
        valider(REF2, "AGT001", "AGT001"), valider(REF2, "AGT003", "AGT001"), valider(REF1, "AGT001", "AGT003")
    )
    assert [(r["rc"], r["etat"]) for r in refus] == [("12", "23513"), ("12", "23503"), ("08", "23505")]


@pytest.mark.regle("SOC-RG-18")
def test_enregistrer_un_refus(jouer):
    refus = ("ACT", "X", {"PASSAGE": 1, "AGENT": "AGT001", "CLE": "A1", "MOTIF": "46"})
    assert rcs(jouer(refus, refus)) == ["00", "08"]


# --- Références


@pytest.mark.regle("SOC-RG-13")
def test_reference_suivante(jouer):
    def reference(jour, perimetre="SOC"):
        return ("REF", "", {"PERIMETRE": perimetre, "DATE": jour})

    rendus = jouer(
        reference(JOUR), reference(JOUR), reference(JOUR, "VIR"), reference("20261222"), reference("00010101")
    )
    assert [r["REFERENCE"] for r in rendus] == [
        f"SOC{JOUR}0000000001",
        f"SOC{JOUR}0000000002",
        f"VIR{JOUR}0000000001",
        "SOC202612220000000004",
        "SOC000101010000000001",
    ]


@pytest.mark.regle("SOC-RG-13")
def test_derniere_reference_puis_refus(jouer):
    outil.executer(BASE, ordres("INSERT INTO SOC.TBSOCCPT VALUES ('SOC', '2026-12-21', 9999999998)", "COMMIT"))
    essai = ("REF", "", {"PERIMETRE": "SOC", "DATE": "20261221"})
    rendus = jouer(essai, ("REF", "", {**essai[2], "REFERENCE": "ANCIENNE"}))
    assert [(r["rc"], r["REFERENCE"]) for r in rendus] == [("00", "SOC202612219999999999"), ("12", "")]


# --- Envois


@pytest.mark.regle("SOC-RG-17")
def test_envois(jouer):
    envoi = {"CONTRAT": "JOURNEE", "EMETTEUR": "SOC"}
    complet = {**envoi, "NUMERO": 1, "DATE": JOUR, "PASSAGE": 1}
    recu = {"CONTRAT": "DEMANDE", "EMETTEUR": "VIR"}
    rendus = jouer(
        ("ENV", "D", envoi),
        ("ENV", "A", complet),
        ("ENV", "D", envoi),
        ("ENV", "A", {**complet, "NUMERO": 2}),
        ("ENV", "D", envoi),
        ("ENV", "E", {**complet, "NUMERO": 2}),
        ("ENV", "D", envoi),
        ("ENV", "E", {**complet, "NUMERO": 2}),
        ("ENV", "A", complet),
        ("ENV", "D", recu),
        ("ENV", "L", {**recu, "NUMERO": 1}),
        ("ENV", "L", {**recu, "NUMERO": 2}),
        ("ENV", "A", {**recu, "NUMERO": 2, "DATE": JOUR, "PASSAGE": 1}),
    )
    assert rcs(rendus) == ["04", "00", "00", "00", "00", "00", "00", "08", "08", "00", "00", "04", "12"]
    assert [(int(rendus[i]["NUMERO"]), rendus[i]["DATE"], rendus[i]["ECRIT"]) for i in (2, 4, 6)] == [
        (1, JOUR, "O"),
        (2, JOUR, "N"),
        (2, JOUR, "O"),
    ]
    assert [rendus[i]["EMPREINTE"] for i in (4, 9, 10)] == ["", "E", "E"]
    assert rendus[12]["etat"] == "23513"


@pytest.mark.regle("SOC-RG-17")
@pytest.mark.parametrize("emetteur", ["SOC", "REF"])
def test_un_envoi_recu_n_est_jamais_note_ecrit(jouer, emetteur):
    """TBSOCECR ne concerne que les envois émis par la banque : même contrat, même numéro, autre émetteur."""
    envoi = {"CONTRAT": "DEMANDE", "NUMERO": 1, "DATE": JOUR, "PASSAGE": 1}
    rendus = jouer(
        ("ENV", "A", {**envoi, "EMETTEUR": emetteur}),
        ("ENV", "E", envoi),
        *(
            ("ENV", fonction, {"CONTRAT": "DEMANDE", "EMETTEUR": e, "NUMERO": 1})
            for e in (emetteur, "VIR")
            for fonction in "LD"
        ),
    )
    assert (rcs(rendus), [r["ECRIT"] for r in rendus[2:]]) == (["00"] * 6, ["O", "O", "N", "N"])


@pytest.mark.regle("SOC-RG-17")
def test_empreinte(jouer):
    """Comparée au calcul de Python : chaque enregistrement s'ajoute à l'empreinte précédente."""
    fichier = ["0DEMANDE", "é€ à " + "X" * 115, "", "9000000001"]
    attendue, rendues = "", []
    for ligne in fichier:
        rendue = jouer(("ENV", "H", {"EMPREINTE": attendue, "LIGNE": ligne}))[0]
        attendue = hashlib.sha256(f"{attendue:64}{ligne:120}".encode("iso8859-15")).hexdigest().upper()
        rendues.append((rendue["rc"], rendue["EMPREINTE"] == attendue))
    assert rendues == [("00", True)] * len(fichier)


# --- Règles communes à tous les modules


@pytest.mark.technique("Sans ligne trouvée, une zone rendue ne garde jamais une ancienne valeur")
def test_aucune_ancienne_valeur(jouer):
    cas = [
        ("CAL", "L", {"DATE": "20201225"}, {"TROUVEE": "20261224", "OUVRE": "O"}),
        ("JOU", "F", {"DATE": JOUR}, {"SUIVANTE": DEMAIN}),
        (
            "PAS",
            "M",
            {"DATE": "20261130", "TRAIT": "PGANCIEN"},
            {"TRAIT": "PGANCIEN", "MOTIF": "E", "NUMERO": 9, "CODE": 12},
        ),
        ("PAR", "D", {"CODE": "INCONNU"}, {"TYPE": "N", "MINI": "1", "MAXI": "9"}),
        ("PAR", "V", {"CODE": "INCONNU", "DATE": JOUR}, {"EFFET": JOUR, "VALEUR": "30", "ACTION": REF1}),
        ("ATT", "L", {"TRAIT": "INCONNU"}, {"DEBUT": JOUR, "FIN": JOUR, "ACTION": REF1}),
        ("ACT", "L", {"REF": "INCONNUE"}, {"TYPE": "PAR", "VALIDEUR": "AGT002"}),
        ("ACT", "C", {"AGENT": "AGT009", "CLE": "A1"}, {"TYPE": "PAR", "VALIDEUR": "AGT002"}),
        ("ACT", "K", {"VALIDEUR": "AGT009", "CLE": "A1"}, {"REF": REF1, "AGENT": "AGT001"}),
        (
            "ACT",
            "S",
            {"REF": REF1, "LIGNE": 1},
            {"LIGNE": 1, "SENS": "A", "OBJET": "ESSAI-DELAI", "DATE": JOUR, "VALEUR": "5"},
        ),
        (
            "ENV",
            "D",
            {"CONTRAT": "INCONNU", "EMETTEUR": "SOC"},
            {"NUMERO": 7, "DATE": JOUR, "EMPREINTE": "E", "ECRIT": "O", "PASSAGE": 1},
        ),
        (
            "ENV",
            "L",
            {"CONTRAT": "INCONNU", "EMETTEUR": "SOC", "NUMERO": 7},
            {"DATE": JOUR, "EMPREINTE": "E", "ECRIT": "O", "PASSAGE": 1},
        ),
    ]
    rendus = jouer(*((objet, fonction, {**ancien, **entree}) for objet, fonction, entree, ancien in cas))
    assert set(rcs(rendus)) == {"04"}
    restes = [(c[:2], zone, r[zone]) for c, r in zip(cas, rendus, strict=True) for zone in c[3] if r[zone].strip("0")]
    assert restes == []


@pytest.mark.technique("Les textes de longueur variable sont enregistrés sans les espaces de fin du COBOL")
def test_textes_sans_espaces_de_fin(jouer):
    demande = {"REF": REF3, "AGENT": "AGT003", "CLE": "A9", "PASSAGE": 1}
    effet = {"CODE": "ESSAI-DELAI", "DATE": "20280101", "VALEUR": "é€ à", "ACTION": REF1}
    detail = {"REF": REF3, "LIGNE": 1, "SENS": "A", "OBJET": "ESSAI-DELAI", "DATE": "20280101", "VALEUR": "é€ à"}
    rendus = jouer(
        ("PAR", "A", effet),
        ("ACT", "D", {**demande, "TYPE": "PAR"}),
        ("ACT", "T", detail),
        ("ACT", "V", {**demande, "VALIDEUR": "AGT004"}),
        ("ACT", "X", {**demande, "MOTIF": "46"}),
        ("CNX", "V"),
    )
    assert rcs(rendus) == ["00"] * 6
    for table, colonne, condition, longueur in (
        ("VAL", "VAL_VALEUR", "VAL_EFFET = '2028-01-01'", 4),
        ("ACT", "ACT_CLE", f"ACT_REF = '{REF3}'", 2),
        ("DET", "DET_VALEUR", f"DET_REF = '{REF3}'", 4),
        ("DEC", "DEC_CLE", f"DEC_REF = '{REF3}'", 2),
        ("REJ", "REJ_CLE", "REJ_PASSAGE = 1", 2),
    ):
        requete = f"SELECT CHAR(LENGTH({colonne})) FROM SOC.TBSOC{table} WHERE {condition}"
        assert outil.lignes(BASE, requete) == [str(longueur)], colonne


# --- Droits


@pytest.mark.regle("SOC-RG-20")
def test_socexe_execute_les_modules_et_rien_d_autre(pilote):
    modules = sorted(chemin.stem for chemin in (acces.RACINE / "src/base").glob("*.sqb"))
    assert (
        outil.lignes(
            BASE,
            "SELECT PKGNAME FROM SYSCAT.PACKAGEAUTH WHERE GRANTEE = 'SOCEXE' AND EXECUTEAUTH = 'Y'"
            " AND BINDAUTH = 'N' AND CONTROLAUTH = 'N'",
        )
        == modules
    )
    assert (
        outil.lignes(
            BASE, "SELECT PKGNAME FROM SYSCAT.PACKAGES WHERE PKGSCHEMA = 'SOC' AND VALID = 'Y' AND ISOLATION = 'CS'"
        )
        == modules
    )
    assert outil.lignes(BASE, "SELECT GRANTEE FROM SYSCAT.TABAUTH WHERE TABSCHEMA = 'SOC' AND GRANTEE = 'SOCEXE'") == []
    assert len(TABLES) == 18


# --- Deux traitements en même temps. Ces tests valident : la journée avance, ils restent les derniers.


def ensemble(pilote, premier: list, second: list) -> tuple[list[dict], list[dict]]:
    """Le second démarre pendant la pause du premier."""
    un = Session(pilote, BASE, *premier)
    time.sleep(1.2)
    deux = Session(pilote, BASE, *second)
    return un.resultats(), deux.resultats()


@pytest.mark.regle("SOC-RG-13")
def test_deux_references_en_meme_temps(pilote):
    essai = ("REF", "", {"PERIMETRE": "XXX", "DATE": JOUR})
    un, deux = ensemble(pilote, [essai, ("PAU", "25"), ("CNX", "V")], [essai, ("CNX", "V")])
    assert (un[0]["REFERENCE"][-2:], deux[0]["REFERENCE"][-2:]) == ("01", "02")


@pytest.mark.regle("SOC-RG-06")
def test_fermer_attend_l_operation_en_cours(pilote):
    """L'opération retient la date ; la fermeture n'obtient son verrou qu'une fois l'opération validée."""
    jour = {"DATE": "20270105"}
    un, deux = ensemble(
        pilote,
        [("JOU", "R"), ("CAL", "A", {**jour, "OUVRE": "O"}), ("PAU", "25"), ("CNX", "V")],
        [("JOU", "V"), ("CAL", "L", jour)],
    )
    assert (rcs(un), rcs(deux)) == (["00"] * 3, ["00"] * 2)


@pytest.mark.regle("SOC-RG-05", "SOC-RG-06")
def test_fermer_attend_un_passage_rendu_a_refaire(pilote):
    """Marquer un passage retient la date : la fermeture verra la marque."""
    jour = {"DATE": "20270108"}
    un, deux = ensemble(
        pilote,
        [
            ("PAS", "I", {"TRAIT": "PGTEMOIN", "NUMERO": 1}),
            ("CAL", "A", {**jour, "OUVRE": "O"}),
            ("PAU", "25"),
            ("CNX", "V"),
        ],
        [("JOU", "V"), ("CAL", "L", jour)],
    )
    assert (rcs(un), rcs(deux)) == (["00"] * 3, ["00"] * 2)


@pytest.mark.regle("SOC-RG-06")
def test_deux_operations_ne_s_attendent_pas(pilote):
    un, deux = ensemble(
        pilote,
        [("JOU", "R"), ("CAL", "A", {"DATE": "20270106", "OUVRE": "O"}), ("PAU", "25"), ("CNX", "V")],
        [("JOU", "R"), ("CAL", "L", {"DATE": "20270106"})],
    )
    assert (rcs(un), rcs(deux)) == (["00"] * 3, ["00", "04"])


@pytest.mark.regle("SOC-RG-06")
def test_un_verrou_trop_long_est_une_erreur(pilote):
    _, deux = ensemble(pilote, [("JOU", "V"), ("PAU", "65")], [("JOU", "V")])
    assert (deux[0]["rc"], deux[0]["code"]) == ("12", -911)


@pytest.mark.regle("SOC-RG-05", "SOC-RG-06")
def test_un_passage_qui_demarre_pendant_la_fermeture(pilote):
    """C-12 : il attend la fermeture, puis reçoit la nouvelle date."""
    un, deux = ensemble(
        pilote,
        [("JOU", "V"), ("PAU", "25"), ("JOU", "A", {"DATE": JOUR, "SUIVANTE": DEMAIN, "PASSAGE": 1}), ("CNX", "V")],
        [("PAS", "D", {"TRAIT": "PGVIRIMP", "VERSION": "0"})],
    )
    assert (rcs(un), deux[0]["rc"], deux[0]["DATE"]) == (["00"] * 3, "00", DEMAIN)


@pytest.mark.regle("SOC-RG-01", "SOC-RG-03")
def test_deux_fermetures_en_meme_temps(pilote):
    fermer = ("JOU", "A", {"DATE": DEMAIN, "SUIVANTE": "20261228", "PASSAGE": 1})
    un, deux = ensemble(pilote, [("JOU", "V"), ("PAU", "25"), fermer, ("CNX", "V")], [("JOU", "V"), fermer])
    assert (rcs(un), deux[0]["DATE"], deux[1]["etat"]) == (["00"] * 3, "20261228", "75003")


@pytest.mark.regle("SOC-RG-19", "SOC-RG-04")
def test_un_traitement_tue(pilote, jouer):
    """Le début, validé à part, reste. Le travail en cours disparaît, et ses verrous avec lui."""
    jour = {"DATE": "20270107"}
    session = Session(
        pilote,
        BASE,
        ("PAS", "D", {"TRAIT": "PGTUE", "VERSION": "0"}),
        ("CNX", "V"),
        ("JOU", "V"),
        ("CAL", "A", {**jour, "OUVRE": "O"}),
        ("PAU", "100"),
    )
    time.sleep(2)
    session.processus.kill()
    session.processus.communicate()
    session.flux.close()
    assert rcs(jouer(("JOU", "V"), ("CAL", "L", jour))) == ["00", "04"]
    assert outil.lignes(
        BASE,
        "SELECT RTRIM(PAS_TRAIT) FROM SOC.TBSOCPAS LEFT JOIN SOC.TBSOCFIN ON FIN_NUMERO = PAS_NUMERO"
        " WHERE PAS_TRAIT = 'PGTUE' AND FIN_NUMERO IS NULL",
    ) == ["PGTUE"]


@pytest.mark.regle("SOC-RG-01", "SOC-RG-13", "SOC-RG-19")
def test_avant_la_premiere_ouverture(pilote):
    """Une base neuve : aucune journée, un passage sans date, puis l'ouverture. Aucune table de trace n'est effacée
    en service : seul le propriétaire vide ici la base jetable, par TRUNCATE."""
    outil.executer(BASE, "COMMIT;\nTRUNCATE TABLE SOC.TBSOCCOU IMMEDIATE;\nCOMMIT;")
    rendus = Session(
        pilote,
        BASE,
        *(("JOU", f) for f in "LRV"),
        ("PAS", "D", {"TRAIT": "PGSOCACT", "VERSION": "0"}),
        ("PAS", "I", {"TRAIT": "PGTEMOIN", "NUMERO": 1}),
        ("JOU", "O", {"DATE": "20261225", "PASSAGE": 1}),
    ).resultats()
    assert (rcs(rendus), rendus[3]["DATE"]) == (["04", "04", "04", "00", "04", "12"], "")
    assert (
        rcs(Session(pilote, BASE, ("JOU", "O", {"DATE": DEMAIN, "PASSAGE": 1}), ("JOU", "V")).resultats()) == ["00"] * 2
    )


@pytest.mark.technique("DASOCCNX : une base sans le socle est refusée, et la connexion fermée (C-11)")
def test_une_autre_base(pilote):
    """Sans le module d'accès dans la base, rien ne peut être lu : c'est ce que montre toute autre base."""
    outil.executer(BASE, "DROP PACKAGE SOC.DASOCCNX;\nCOMMIT;")
    rendu = Session(pilote, BASE, ("CAL", "L", {"DATE": JOUR})).tout()
    assert (rendu[0]["rc"], rendu[0]["MOTIF"], rendu[0]["code"], rendu[1]["rc"]) == ("12", "B", -805, "12")
