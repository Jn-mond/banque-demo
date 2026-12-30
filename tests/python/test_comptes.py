"""Règles des comptes et des demandes, comparées à un calcul indépendant."""

import random
import re
from datetime import date, timedelta
from itertools import product
from pathlib import Path

import pytest

from pilote_ref import (
    COMPTABLE,
    COMPTE,
    LIGNE,
    MANDAT,
    RUBRIQUES,
    VALIDATION,
    act,
    appel,
    eta,
    man,
    ouverture,
    personne,
    reponse,
    reponses,
    rub,
    titulaire,
)
from test_personnes import dans, jours, majorite

JOUR = date(2026, 12, 23)
VEILLE, LENDEMAIN = "20261222", "20261224"
SOCIETE = personne("S")
CONCEPTION = Path(__file__).resolve().parents[2] / "docs/conception/REF_LOT1.md"


def reelle(texte: str) -> date | None:
    """Une date AAAAMMJJ, sans rien autour."""
    try:
        return date(int(texte[:4]), int(texte[4:6]), int(texte[6:])) if re.fullmatch(r"\d{8}", texte) else None
    except ValueError:
        return None


def comparer(appels: list[list[str]], attendus: list[str], cas: list) -> None:
    lues = reponses(appels)
    assert [(c, lu, a) for c, lu, a in zip(cas, lues, attendus, strict=True) if lu != a][:5] == []


# --- Délais


@pytest.mark.regle("REF-RG-23")
def test_deux_mois_de_preavis_a_chaque_jour_de_neuf_ans():
    tous = jours(date(2023, 1, 1), date(2031, 12, 31))
    comparer([appel("DEL", fonction="P", date=f"{jour:%Y%m%d}") for jour in tous],
             [f"0000 {dans(jour, 2):%Y%m%d}." for jour in tous], tous)


@pytest.mark.regle("REF-RG-23")
@pytest.mark.parametrize(("lettre", "premier_jour"), [
    ("20261223", "20270223"), ("20261228", "20270228"), ("20261229", "20270301"), ("20261230", "20270301"),
    ("20261231", "20270301"), ("20271229", "20280229"), ("20271231", "20280301"), ("20261130", "20270130"),
])
def test_preavis_en_fin_de_mois(lettre, premier_jour):
    assert reponse("DEL", fonction="P", date=lettre) == f"0000 {premier_jour}."


@pytest.mark.regle("REF-RG-22", "REF-RG-29")
def test_delais_en_jours():
    tous = jours(date(2026, 12, 1), date(2028, 3, 31))
    cas = [("C", jour, n) for jour in tous[::5] for n in range(1, 31)] + [("D", jour, 7) for jour in tous]
    comparer([appel("DEL", fonction=f, date=f"{j:%Y%m%d}", jours=f"{n:02}" if f == "C" else "") for f, j, n in cas],
             [f"0000 {j + timedelta(days=n):%Y%m%d}." for _, j, n in cas], cas)


@pytest.mark.regle("REF-RG-22", "REF-RG-23", "REF-RG-29")
def test_delais_refuses():
    cas = [("C", COMPTABLE, "00"), ("C", COMPTABLE, "31"), ("C", COMPTABLE, ""), ("C", COMPTABLE, "3"),
           ("P", "20261232", ""), ("C", "", "30"), ("D", "20270229", ""), ("P", "99991101", ""),
           ("C", "99991202", "30"), ("D", "99991225", "")]
    assert reponses([appel("DEL", fonction=f, date=d, jours=j) for f, d, j in cas]) == ["0023         ."] * len(cas)
    limites = [("P", "99991031", "", "99991231"), ("C", "99991201", "30", "99991231"),
               ("D", "99991224", "", "99991231")]
    assert reponses([appel("DEL", fonction=f, date=d, jours=j) for f, d, j, _ in limites]) == [
        f"0000 {fin}." for *_, fin in limites]


# --- IBAN


def iban(banque: str, guichet: str, ordre: int) -> str:
    """Clé RIB, puis clé de l'IBAN : FR vaut 1527 et passe à la fin, suivi de 00."""
    cle_rib = 97 - (89 * int(banque) + 15 * int(guichet) + 3 * ordre) % 97
    corps = f"{banque}{guichet}{ordre:011}{cle_rib:02}"
    return f"FR{98 - int(corps + '152700') % 97:02}{corps}"


@pytest.mark.regle("REF-RG-12")
def test_iban_compare_a_un_calcul_sur_grands_nombres():
    tirage = random.Random(12)
    cas = [("99903", "00001", n) for n in [*range(1, 3000), 99_999_999_998, 99_999_999_999]]
    cas += [(f"{tirage.randrange(10**5):05}", f"{tirage.randrange(10**5):05}", tirage.randrange(1, 10**11))
            for _ in range(5000)]
    attendus = [iban(*c) for c in cas]
    for lu in attendus:  # contrôle de la référence elle-même : une clé juste laisse un reste de 1, ou de 0
        assert int(lu[4:] + "1527" + lu[2:4]) % 97 == 1
        assert int(lu[4:]) % 97 == 0
    assert {lu[2:4] for lu in attendus} == {"76"}  # le RIB est un multiple de 97
    assert {lu[-2:] for lu in attendus} == {f"{n:02}" for n in range(1, 98)}
    comparer([appel("IBA", banque=b, guichet=g, ordre=f"{n:011}") for b, g, n in cas],
             [f"0000 {lu}." for lu in attendus], cas)


@pytest.mark.regle("REF-RG-12")
def test_iban_impossible():
    bon = {"banque": "99903", "guichet": "00001", "ordre": "00000000001"}
    cas = [{"ordre": "00000000000"}, {"ordre": ""}, {"ordre": "1"}, {"banque": ""}, {"banque": "9990A"},
           {"guichet": "0001"}, {"guichet": " 0001"}, {"banque": "-9903"}]
    assert reponses([appel("IBA", **{**bon, **c}) for c in cas]) == ["0027" + " " * 28 + "."] * len(cas)


# --- Qualité d'une personne


def qualite(fonction: str, jour: str, p: str) -> str:
    p = f"{p:12}"
    connue, genre, decedee, verifiee, naissance = *p[:4], p[4:].strip()
    if fonction not in "AE" or not reelle(jour) or connue not in "ON":
        return "0028"
    if connue == "N":
        return "1304"
    if genre not in "PS" or decedee not in "ON" or verifiee not in "ON":
        return "0028"
    if (genre == "P" and not reelle(naissance)) or (genre == "S" and (naissance or decedee == "O")):
        return "0028"
    if decedee == "O":
        return "1304"
    if fonction == "E":
        return "0000"
    if verifiee == "N":
        return "0601"
    return "0401" if genre == "P" and majorite(reelle(naissance)) > reelle(jour) else "0000"


@pytest.mark.regle("REF-RG-04", "REF-RG-06", "REF-RG-13")
def test_qualite_toutes_les_combinaisons():
    naissances = ["19900714", "20081223", "20081224", "20270101", "19870229", ""]
    cas = [(f, j, f"{c}{g}{d}{v}{n:8}") for f, j, c, g, d, v, n in
           product("AEX", (COMPTABLE, "20261232"), "ON?", "PS?", "ON?", "ON?", naissances)]
    attendus = [qualite(*c) for c in cas]
    assert set(attendus) == {"0000", "0028", "0401", "0601", "1304"}
    comparer([appel("QUA", fonction=f, date=j, personne=p) for f, j, p in cas], attendus, cas)


# --- Ouverture


def ouverture_attendue(forme: str, convention: str, maxi: int, liste: list[tuple]) -> str:
    """Liste : numéro, qualité, type, représentants, bénéficiaires."""
    if forme not in ("I", "J"):
        return "1305"
    if not reelle(convention):
        return "1306"
    if reelle(convention) > JOUR:
        return "1301"
    if len(liste) != 1 if forme == "I" else len(liste) < 2:
        return "1302"
    if forme == "J" and len(liste) > maxi:
        return "1401"
    for rang, (numero, sorte_de_personne, sorte, representants, beneficiaires) in enumerate(liste):
        if numero in [autre[0] for autre in liste[:rang]]:
            return "1402"
        if (motif := qualite("A", COMPTABLE, sorte_de_personne)) != "0000":
            return "0029" if motif == "0028" else motif
        if sorte_de_personne == SOCIETE:
            if sorte == "C":
                return "0029"
            if forme == "J":
                return "1303"
            if not representants or not beneficiaires:
                return "0702" if representants else "0701"
        elif forme == "J" and sorte != "C":
            return "1403"
    return "0000"


@pytest.mark.regle("REF-RG-04", "REF-RG-06", "REF-RG-07", "REF-RG-13", "REF-RG-14")
def test_ouvertures_tirees_au_hasard():
    """Surtout des ouvertures justes, avec un ou deux défauts : chaque motif est atteint, seul puis suivi d'un autre."""
    tirage = random.Random(13)
    defauts = [personne(verifiee="N"), personne(naissance="20081224"), personne(connue="N"), personne(decedee="O"),
               SOCIETE, personne("S", verifiee="N"), personne(naissance="19870229")]
    cas = []
    for _ in range(12_000):
        forme, maxi = tirage.choice("IJJJ"), tirage.choice((2, 4, 10))
        nombre = tirage.choice((0, 1, 2)) if tirage.random() < 0.1 else 1 if forme == "I" else tirage.randint(2, maxi)
        if tirage.random() < 0.08:
            nombre = min(maxi + 1, 10)
        liste = []
        for rang in range(nombre):
            sorte_de_personne = tirage.choice(defauts) if tirage.random() < 0.12 else personne()
            if forme == "I" and tirage.random() < 0.5:
                sorte_de_personne = SOCIETE
            sorte = tirage.choice("ME") if sorte_de_personne == SOCIETE or tirage.random() < 0.06 else "C"
            if sorte_de_personne == SOCIETE and tirage.random() < 0.1:
                sorte = "C"
            numero = f"P{tirage.randint(1, nombre) if tirage.random() < 0.05 else rang + 1:09}"
            liste.append((numero, sorte_de_personne, sorte, tirage.choice((0, 1, 2)), tirage.choice((0, 1, 2))))
        convention = tirage.choice(("20261224", "", "20261232", "20261221 X")) if tirage.random() < 0.05 else (
            tirage.choice(("20261221", COMPTABLE, "20200101")))
        cas.append(("K" if tirage.random() < 0.02 else forme, convention, maxi, liste))
    attendus = [ouverture_attendue(*c) for c in cas]
    assert set(attendus) == {"0000", "0029", "0401", "0601", "0701", "0702", "1301", "1302", "1303", "1304", "1305",
                             "1306", "1401", "1402", "1403"}
    comparer([ouverture(*(titulaire(*t) for t in liste), forme=f, convention=c, maxi=f"{m:02}")
              for f, c, m, liste in cas], attendus, cas)


@pytest.mark.regle("REF-RG-14")
def test_nombre_de_titulaires_d_un_compte_joint():
    tous = [titulaire(f"P{n:09}") for n in range(1, 11)]
    cas = [(maxi, n) for maxi in range(2, 11) for n in range(12)]
    comparer([ouverture(*tous[:n], forme="J", maxi=f"{maxi:02}", nombre=n) for maxi, n in cas],
             ["1302" if n < 2 else "1401" if n > maxi else "0000" for maxi, n in cas], cas)
    assert reponses([ouverture(*tous, forme="J", maxi="10", nombre=999)]) == ["1401"]


@pytest.mark.regle("REF-RG-14")
def test_deux_fois_la_meme_personne_a_chaque_place():
    paires = [(a, b) for b in range(1, 11) for a in range(1, b)]
    appels = [ouverture(*(titulaire(f"P{a if n == b else n:09}") for n in range(1, 11)), forme="J", maxi="10")
              for a, b in paires]
    assert reponses(appels) == ["1402"] * 45


@pytest.mark.regle("REF-RG-06", "REF-RG-14")
def test_un_defaut_a_chaque_place():
    fautifs = {"0601": {"qualite": personne(verifiee="N")}, "0401": {"qualite": personne(naissance="20081224")},
               "1303": {"qualite": SOCIETE, "sorte": "E", "representants": 1, "beneficiaires": 1},
               "1304": {"qualite": personne(decedee="O")}, "1403": {"sorte": "M"}}
    cas = [(motif, place) for motif in fautifs for place in range(1, 11)]
    appels = [ouverture(*(titulaire(f"P{n:09}", **(fautifs[motif] if n == place else {})) for n in range(1, 11)),
                        forme="J", maxi="10") for motif, place in cas]
    assert reponses(appels) == [motif for motif, _ in cas]


@pytest.mark.regle("REF-RG-13")
def test_ouvertures_impossibles():
    un = titulaire()
    cas = [ouverture(un, fonction="X"), ouverture(un, fonction=""), ouverture(un, date="20261232"),
           ouverture(un, date=""), ouverture(un, maxi="01"), ouverture(un, maxi="11"), ouverture(un, maxi=""),
           appel("OUV", fonction="O", date=COMPTABLE, forme="I", convention=COMPTABLE, maxi="04", titulaire1=un),
           ouverture(titulaire("")), ouverture(titulaire(sorte="X")), ouverture(titulaire(sorte="")),
           ouverture(titulaire(qualite=SOCIETE, sorte="E")[:23]),
           ouverture(titulaire(qualite=SOCIETE, sorte="E", representants=1)[:26])]
    assert reponses(cas) == ["0029"] * len(cas)
    formes = [ouverture(un, forme=f) for f in ("", "N", "i", "IJ", " I", "I" + " " * 98 + "X")]
    assert reponses(formes) == ["1305"] * len(formes)


def representant(**changements: str) -> list[str]:
    return appel("OUV", **{"fonction": "R", "date": COMPTABLE, "personne": personne(), "piece": "PV0001",
                           **changements})


def beneficiaire(**changements: str) -> list[str]:
    return appel("OUV", **{"fonction": "B", "date": COMPTABLE, "personne": personne(), "titre": "C", "taux": "60.00",
                           "lien": "N", "autres": "000", **changements})


@pytest.mark.regle("REF-RG-04", "REF-RG-06", "REF-RG-07")
def test_representants():
    cas = {"0000": [{}, {"piece": "P" * 35}, {"personne": personne(naissance="20081223")}],
           "0705": [{"piece": ""}, {"piece": "-"}], "1001": [{"piece": "P" * 36}],
           "1002": [{"piece": " PV"}, {"piece": "PV<"}], "0601": [{"personne": personne(verifiee="N")}],
           "0401": [{"personne": personne(naissance="20081224")}], "0706": [{"personne": SOCIETE}],
           "1304": [{"personne": personne(connue="N")}, {"personne": personne(decedee="O"), "piece": ""}],
           "0029": [{"personne": ""}, {"date": ""}, {"date": "20261232"}]}
    liste = [(motif, c) for motif, tous in cas.items() for c in tous]
    comparer([representant(**c) for _, c in liste], [motif for motif, _ in liste], liste)


@pytest.mark.regle("REF-RG-07")
def test_chaque_centieme_de_taux():
    tous = [n / 100 for n in range(10_102)]
    for titre in "CV":
        comparer([beneficiaire(titre=titre, taux=f"{t:.2f}") for t in tous],
                 ["0703" if n <= 2500 else "0000" if n <= 10_000 else "0708" for n in range(10_102)], tous)


@pytest.mark.regle("REF-RG-07")
def test_beneficiaires():
    faux = ["", "25,01", "25.1", "60", "060.00", "-60.00", "60.00 X", " 60.00", "60.00" + " " * 94 + "X", "60.000"]
    cas = [("0708", {"titre": t, "taux": x}) for t in "CV" for x in faux]
    cas += [("0000", {"titre": "A", "taux": ""}), ("0708", {"titre": "A"}), ("0709", {"titre": ""}),
            ("0709", {"titre": "X"}), ("0709", {"titre": "CV"}), ("0709", {"titre": " C"}),
            ("0000", {"titre": "D", "taux": "", "lien": "O"}), ("0708", {"titre": "D", "lien": "O"}),
            ("0707", {"titre": "D", "taux": ""}), ("0704", {"titre": "D", "taux": "", "lien": "O", "autres": "001"}),
            ("0704", {"titre": "D", "taux": "", "lien": "O", "autres": "100"}),
            ("0000", {"lien": "O", "autres": "005"}),
            # Un bénéficiaire est vivant et connu ; ni vérification ni majorité ne sont demandées.
            ("0000", {"personne": personne(verifiee="N", naissance="20200101")}), ("0706", {"personne": SOCIETE}),
            ("1304", {"personne": personne(connue="N")}), ("1304", {"personne": personne(decedee="O")}),
            ("0029", {"personne": ""}), ("0029", {"lien": ""}), ("0029", {"autres": ""}), ("0029", {"date": ""})]
    comparer([beneficiaire(**c) for _, c in cas], [motif for motif, _ in cas], cas)


# --- Mandats


def mandat_attendu(c: dict[str, str]) -> str:
    """Motif, puis pouvoir pour la lecture."""
    fonction, jour = c["fonction"], reelle(c["date"])
    debut, terme, fin = (c.get(z, "") for z in ("debut", "terme", "fin"))
    if fonction != "A" and c["autre"] == "O":
        return "1802"
    if fonction == "D":
        if c["accords"] != c["titulaires"]:
            return "1701"
        if (motif := qualite("A", c["date"], c["personne"])) != "0000":
            return "0030" if motif == "0028" else motif
        if c["lien"] == "O" or c["mandat"] == "O":
            return "1704" if c["lien"] == "O" else "1705"
        if not reelle(debut):
            return "1706"
        if reelle(debut) < jour:
            return "1702"
        if terme and not reelle(terme):
            return "1706"
        return "1703" if terme and reelle(terme) < reelle(debut) else "0000"
    if fonction == "R" and c["accords"] == "00" or fonction == "N" and c["mandataire"] == "N":
        return "1802"
    if not debut:
        return "1803"
    if not reelle(debut) or terme and not reelle(terme) or fin and not reelle(fin):
        return "0030"
    termine = bool(terme and jour > reelle(terme) or fin and jour >= reelle(fin))
    if fonction == "A":
        return "0000 " + ("N" if termine or jour < reelle(debut) else "O")
    return "1801" if termine else "0000"


def comparer_mandats(cas: list[dict[str, str]], motifs: set[str]) -> None:
    attendus = [a if " " in (a := mandat_attendu({**MANDAT, **c})) else f"{a}  " for c in cas]
    assert {a.strip() for a in attendus} == motifs
    comparer([man(**c) for c in cas], [f"{a}." for a in attendus], cas)


DATES = ["", "20261221", VEILLE, COMPTABLE, LENDEMAIN, "20261228", "20261232"]


@pytest.mark.regle("REF-RG-04", "REF-RG-06", "REF-RG-17")
def test_donner_un_mandat_toutes_les_combinaisons():
    personnes = [personne(), SOCIETE, personne(verifiee="N"), personne(naissance="20081224"), personne(connue="N"),
                 personne(decedee="O"), "O"]
    cas = [{"fonction": "D", "accords": a, "autre": x, "personne": p, "lien": li, "mandat": m, "debut": d, "terme": t}
           for a, x, p, li, m, d, t in product(("00", "01", "02"), "ON", personnes, "ON", "ON", DATES, DATES)]
    comparer_mandats(cas, {"0000", "0030", "0401", "0601", "1304", "1701", "1702", "1703", "1704", "1705", "1706",
                           "1802"})


@pytest.mark.regle("REF-RG-18")
def test_finir_et_lire_un_mandat_toutes_les_combinaisons():
    cas = [{"fonction": f, "accords": a, "mandataire": m, "autre": x, "debut": d, "terme": t, "fin": n}
           for f, a, m, x, d, t, n in product("RNA", ("00", "01", "02"), "ON", "ON", DATES, DATES, DATES)]
    comparer_mandats(cas, {"0000", "0000 O", "0000 N", "0030", "1801", "1802", "1803"})


@pytest.mark.regle("REF-RG-18")
def test_pouvoir_a_chaque_jour():
    """Le terme est inclus ; le jour de la fin ne l'est pas."""
    tous = jours(date(2026, 12, 20), date(2027, 1, 5))
    lire = {"fonction": "A", "debut": COMPTABLE, "terme": LENDEMAIN}
    for changement, actifs in (({}, (3, 4)), ({"fin": LENDEMAIN}, (3,)), ({"fin": COMPTABLE}, ()),
                               ({"terme": ""}, range(3, 17)), ({"terme": "", "fin": "20261228"}, range(3, 8))):
        lues = reponses([man(**{**lire, **changement, "date": f"{jour:%Y%m%d}"}) for jour in tous])
        assert lues == [f"0000 {'O' if n in actifs else 'N'}." for n in range(17)], changement


@pytest.mark.regle("REF-RG-17", "REF-RG-18")
def test_mandats_impossibles():
    cas = [{"fonction": f, **c} for f in "DRN" for c in
           ({"date": ""}, {"date": "20261232"}, {"titulaires": "00", "accords": "00"}, {"titulaires": "11"},
            {"titulaires": ""}, {"accords": "03"}, {"accords": ""}, {"autre": ""})]
    cas += [{"fonction": "X"}, {"fonction": ""}, {"lien": ""}, {"mandat": ""}, {"fonction": "N", "mandataire": ""},
            {"fonction": "A", "date": ""}, {"fonction": "A", "debut": "20261228 X"},
            {"fonction": "A", "terme": "20261228 X"}]
    assert reponses([man(**c) for c in cas]) == ["0030  ."] * len(cas)
    assert reponses([man(debut="20261228 X"), man(terme="20261228 X"), man(titulaires="10", accords="10")]) == [
        "1706  .", "1706  .", "0000  ."]


# --- État et forme


def etat_attendu(c: dict[str, str]) -> str:
    fonction, etat, forme, jour = c["fonction"], c["etat"], c["forme"], reelle(c["date"])
    motifs, limite, piece_absente = [], "", c["piece"] == ""
    if etat == "C" and fonction != "F":
        motifs = ["2501"]
    elif fonction == "D":
        motifs += ["1501"] if c["autre"] == "O" or c["accords"] == "00" else []
        motifs += ["1502"] if forme == "I" else []
        forme = "N"
    elif fonction in "CBR":
        motifs += ["1601"] if etat != ("E" if fonction == "R" else "O") else []
        if fonction == "R" and etat == "O":
            return f"1601 {'':10} 1 {'1601':0<20}"  # aucune clôture en cours : ni origine, ni accord à lire
        if fonction == "C" or fonction == "R" and c["origine"] == "C":
            motifs += ["1501"] if c["autre"] == "O" else []
            motifs += ["2201"] if c["accords"] != c["titulaires"] else []
        if fonction == "B":
            lettre = reelle(c["lettre"])
            motifs += ["2303"] if not c["lettre"] else ["2304"] if not lettre else ["2302"] if lettre > jour else []
            limite = f"{dans(lettre, 2):%Y%m%d}" if lettre else ""
        if (fonction == "B" or fonction == "R" and c["origine"] == "B") and piece_absente and "2303" not in motifs:
            motifs += ["2303"]
        if fonction == "C":
            limite = f"{jour + timedelta(days=int(c['jours'])):%Y%m%d}"
        etat = "O" if fonction == "R" else "E"
    elif fonction == "F" and etat != "C":
        motifs += ["2401"] if etat == "O" else []
        motifs += ["2301"] if etat == "E" and c["origine"] == "B" and jour < reelle(c["limite"]) else []
        motifs += ["2402"] if c["blocage"] == "O" else []
        motifs += ["2403"] if c["solde"] == "N" else []
        motifs += ["2404"] if c["attente"] == "O" else []
        etat = "C"
    if motifs:
        return f"{motifs[0]} {'':10} {len(motifs)} {''.join(motifs):0<20}"
    return f"0000 {etat}{forme}{limite:8} 0 {'0' * 20}"


def comparer_etats(cas: list[dict[str, str]]) -> set[str]:
    attendus = [etat_attendu({**COMPTE, **c}) for c in cas]
    comparer([eta(**c) for c in cas], attendus, cas)
    return {a[:4] for a in attendus}


@pytest.mark.regle("REF-RG-15", "REF-RG-16", "REF-RG-22", "REF-RG-25")
def test_demandes_du_client_toutes_les_combinaisons():
    cas = [{"fonction": f, "etat": e, "forme": g, "accords": a, "autre": x, "jours": j}
           for f, e, g, a, x, j in product("MDC", "OEC", "IJN", ("00", "01", "02"), "ON", ("01", "30"))]
    assert comparer_etats(cas) == {"0000", "1501", "1502", "1601", "2201", "2501"}


@pytest.mark.regle("REF-RG-16", "REF-RG-23", "REF-RG-25")
def test_demandes_de_la_banque_toutes_les_combinaisons():
    lettres = ["", VEILLE, COMPTABLE, LENDEMAIN, "20261232", "20261130", "20261031", "20261130X",
               "20261130" + " " * 91 + "X"]
    cas = [{"fonction": "B", "etat": e, "lettre": d, "piece": p, "accords": a, "autre": x}
           for e, d, p, a, x in product("OEC", lettres, ("", "LR0001"), ("00", "02"), "ON")]
    assert comparer_etats(cas) == {"0000", "1601", "2302", "2303", "2304", "2501"}


@pytest.mark.regle("REF-RG-16", "REF-RG-25")
def test_retirer_une_cloture_toutes_les_combinaisons():
    cas = [{"fonction": "R", "etat": e, "origine": o, "piece": p, "accords": a, "autre": x, "forme": g}
           for e, o, p, a, x, g in product("OEC", "CB", ("", "LR0001"), ("00", "01", "02"), "ON", "IJN")]
    assert comparer_etats(cas) == {"0000", "1501", "1601", "2201", "2303", "2501"}


@pytest.mark.regle("REF-RG-16", "REF-RG-22", "REF-RG-23", "REF-RG-24", "REF-RG-25")
def test_clore_toutes_les_combinaisons():
    """Chaque condition manquante est nommée. Le client n'a pas de premier jour, et un retard n'empêche rien."""
    cas = [{"fonction": "F", "etat": e, "origine": o, "limite": li, "blocage": b, "solde": s, "attente": a, "forme": g}
           for e, o, li, b, s, a, g in
           product("OEC", "CB", (VEILLE, COMPTABLE, LENDEMAIN), "ON", "ON", "ON", "IJN")]
    assert comparer_etats(cas) == {"0000", "2301", "2401", "2402", "2403", "2404"}


@pytest.mark.regle("REF-RG-16")
def test_les_neuf_passages():
    """Un passage part d'un état et arrive à un autre. Rester au même état n'est jamais un passage."""
    faits = set()
    for etat, fonction in product("OEC", "MDCBRF"):
        lue = reponses([eta(fonction, etat=etat)])[0]
        if lue.startswith("0000") and lue[5] != etat:
            faits.add((etat, lue[5]))
    assert faits == {("O", "E"), ("E", "O"), ("E", "C")}


@pytest.mark.regle("REF-RG-23")
def test_reference_de_la_lettre():
    cas = {"P" * 35: "0000", "P" * 36: "1001", " LR": "1002", "LR<": "1002", "-": "2303"}
    for fonction in ({"fonction": "B"}, {"fonction": "R", "etat": "E", "origine": "B"}):
        assert [lue[:4] for lue in reponses([eta(**fonction, piece=p) for p in cas])] == list(cas.values())


@pytest.mark.regle("REF-RG-16", "REF-RG-24")
def test_etats_impossibles():
    commun = ({"date": ""}, {"date": "20261232"}, {"etat": ""}, {"etat": "X"}, {"forme": ""}, {"forme": "X"})
    accords = ({"titulaires": "00", "accords": "00"}, {"titulaires": "11"}, {"titulaires": ""}, {"accords": "03"},
               {"accords": ""}, {"autre": ""})
    cloture = ({"origine": ""}, {"limite": ""}, {"limite": "20261232"}, {"blocage": ""}, {"solde": ""}, {"attente": ""})
    cas = [{"fonction": f, **c} for f in "MDCB" for c in commun] + [{"fonction": f, **c} for f in "DC" for c in accords]
    cas += [{"fonction": f, "etat": "E", **c} for f in "RF" for c in (*commun[:2], *commun[4:])]
    cas += [{"fonction": "R", "etat": "E", **c} for c in accords + cloture[:1]]
    cas += [{"fonction": "F", "etat": "E", **c} for c in cloture]
    cas += [{"fonction": "F", "etat": "O", **c} for c in cloture[3:]]
    cas += [{"fonction": "C", "jours": j} for j in ("", "00", "31")] + [{"fonction": "X"}, {"fonction": ""}]
    cas += [{"fonction": "C", "date": "99991231"}, {"fonction": "B", "date": "99991231", "lettre": "99991231"}]
    comparer([eta(**c) for c in cas], [f"0031 {'':10} 1 {'0031':0<20}"] * len(cas), cas)


# --- Agent, clé, référence


@pytest.mark.regle("REF-RG-20", "REF-RG-30", "REF-RG-31")
def test_lignes():
    reference = VALIDATION["reference"]
    types, immediats = list(TYPES), {"BLO", "DCD", "RMA"}
    comparer([act(LIGNE, type=t) for t in types], ["0000 I." if t in immediats else "0000 A." for t in types], types)
    comparer([act(LIGNE, type=t, sens="V", reference=reference) for t in types],
             ["3006  ." if t in immediats else "0000 V." for t in types], types)
    cas = [("3103", {"sens": ""}), ("3103", {"sens": "X"}), ("3102", {"agent": "agt001"}), ("3102", {"agent": "AGT01"}),
           ("3102", {"agent": " AGT01"}), ("3102", {"agent": "AGT-01"}), ("3102", {"agent": ""}), ("3102", {"cle": ""}),
           ("3102", {"cle": " A1"}), ("3102", {"cle": "A<"}), ("3102", {"cle": "-"}),
           ("3104", {"reference": reference}),
           ("3104", {"reference": " " * 20 + "X"}), ("3002", {"sens": "V"}),
           ("3002", {"sens": "V", "reference": reference[:20]}),
           ("3002", {"sens": "V", "reference": "VIR" + reference[3:]}),
           ("3002", {"sens": "V", "reference": "REF20261223000000000A"}), ("0032", {"fonction": ""}),
           ("0032", {"fonction": "X"})]
    comparer([act(LIGNE, **c) for _, c in cas], [f"{motif}  ." for motif, _ in cas], cas)
    assert reponses([act(LIGNE, cle="C" * 35), act(LIGNE, agent="123456"), act(LIGNE, agent="AIJRSZ")]) == [
        "0000 A."] * 3


@pytest.mark.regle("REF-RG-31")
def test_cle_deja_connue():
    assert [reponses([act(LIGNE, fonction="C", contenu=c)])[0] for c in ("O", "N", "", "X")] == [
        "0000  .", "3101  .", "0032  .", "0032  ."]


@pytest.mark.regle("REF-RG-20", "REF-RG-30")
def test_valider_toutes_les_combinaisons():
    def attendu(recherche, sorte, demandee, demandeur, application):
        if recherche == "?" or recherche == "O" and (application == "?" or demandeur != demandeur.upper()):
            return "0032"
        if recherche == "N" or sorte != demandee:
            return "3002"
        if sorte in ("BLO", "DCD", "RMA"):
            return "3006"
        return "3003" if application == "O" else "3001" if demandeur == VALIDATION["agent"] else "0000"

    cas = list(product("ON?", ("OUV", "LEV", "BLO"), ("OUV", "LEV", "BLO"), ("AGT001", "AGT002", "agt002"), "ON?"))
    comparer([act(VALIDATION, recherche=r, type=t, type_demande=d, demandeur=a, application=p)
              for r, t, d, a, p in cas], [f"{attendu(*c)}  ." for c in cas], cas)
    # Une même personne ne passe pas pour deux grâce à l'écriture de son code.
    assert reponses([act(VALIDATION, agent="agt001"), act(VALIDATION, demandeur="")]) == ["3102  .", "0032  ."]


@pytest.mark.regle("REF-RG-20")
def test_blocage_a_lever():
    assert reponses([act(VALIDATION, fonction="B", blocage=b) for b in ("A", "L", "I", "", "X")]) == [
        "0000  .", "2001  .", "2001  .", "0032  .", "0032  ."]


# --- Rubriques


GROUPES = {"adresse": ["ADRNUM", "ADRRUE", "ADRCP", "ADRVILLE", "ADRPAYS"],
           "justificatif": ["JUSTYPE", "JUSNUM", "JUSPAYS", "JUSDATE"]}
SUITES = {"ACCORD", "TITUL", "TYPECLI", "REPRES", "PIECE", "BENEF", "BENTITRE"}  # rangs 1, 2, 3... sans trou
LIBRES = {"EFFECTIF", "AFFAIRES", "BILAN", "BENTAUX"}  # le rang de la rubrique qu'elles complètent
LIENS = {"TITUL": "TYPECLI", "TYPECLI": "TITUL", "EFFECTIF": "TITUL", "AFFAIRES": "TITUL", "BILAN": "TITUL",
         "REPRES": "PIECE", "PIECE": "REPRES", "BENEF": "BENTITRE", "BENTITRE": "BENEF", "BENTAUX": "BENEF",
         "JUSTYPE": "JUSNUM", "JUSNUM": "JUSPAYS", "JUSPAYS": "JUSDATE", "JUSDATE": "JUSTYPE",
         "ADRNUM": "ADRVILLE", "ADRRUE": "ADRVILLE", "ADRCP": "ADRVILLE", "ADRVILLE": "ADRPAYS", "ADRPAYS": "ADRVILLE"}


def lire_conception() -> dict[str, tuple[list[str], list[str]]]:
    """Le tableau des rubriques, tel qu'il est écrit dans la conception : obligatoires, facultatives."""
    table = {}
    for types, *colonnes in re.findall(r"^\| ((?:`[A-Z]{3}`(?:, )?)+) \| ([^|]*) \| ([^|]*) \|$",
                                       CONCEPTION.read_text("utf-8"), re.M):
        for groupe, noms in GROUPES.items():
            colonnes[1] = colonnes[1].replace(groupe, " ".join(f"`{nom}`" for nom in noms))
        listes = tuple(re.findall(r"`([A-Z]+)`", colonne) for colonne in colonnes)
        if listes[0]:
            table.update(dict.fromkeys(re.findall(r"[A-Z]{3}", types), listes))
    return table


TYPES = lire_conception()


def a_plusieurs(sorte: str, nom: str) -> bool:
    """PIECE et TITUL n'ont plusieurs rangs que dans une liste de personnes."""
    return nom == "ACCORD" or sorte in ("REP", "OUV") and nom in SUITES | LIBRES


def rubriques_attendues(sorte: str, liste: list[tuple[str, str, str]]) -> str:
    if sorte not in TYPES:
        return "3007"
    obligatoires, facultatives = TYPES[sorte]
    vues = set()
    for nom, rang, valeur in liste:
        if nom not in obligatoires + facultatives:
            return "3005"
        if not re.fullmatch(r"\d{3}", rang) or rang == "000" or rang != "001" and not a_plusieurs(sorte, nom):
            return "3008"
        if not valeur.strip():
            return "3004"
        if (nom, rang) in vues:
            return "3005"
        vues.add((nom, rang))
    noms = {nom for nom, _ in vues}
    if {(nom, "001") for nom in obligatoires} - vues or sorte in ("MOD", "COR") and noms == set(obligatoires):
        return "3004"
    for nom, rang, _ in liste:
        if a_plusieurs(sorte, nom) and nom in SUITES and rang != "001" and (nom, f"{int(rang) - 1:03}") not in vues:
            return "3008"
        lien = LIENS.get(nom)
        if lien in obligatoires + facultatives and (lien, rang) not in vues:
            return "3004"
    return "0000"


def demande(sorte: str, noms: list[str], personnes: int = 1) -> list[tuple[str, str, str]]:
    return [(nom, f"{rang:03}", "X") for nom in noms
            for rang in range(1, (personnes if a_plusieurs(sorte, nom) else 1) + 1)]


@pytest.mark.regle("REF-RG-30")
def test_le_tableau_de_la_conception_est_lu_en_entier():
    assert len(TYPES) == 22
    assert TYPES["CLF"] == (["COMPTE"], [])
    assert TYPES["MOD"][1] == ["NOM", "PRENOMS", "DENOMIN", "FORMEJUR", "SIREN", *GROUPES["adresse"],
                               *GROUPES["justificatif"], "HOMONYME"]


@pytest.mark.regle("REF-RG-30")
@pytest.mark.parametrize("sorte", TYPES)
def test_rubriques_de_chaque_type(sorte):
    """Minimum, tout, tout avec dix personnes ; puis chaque rubrique ôtée ou ajoutée, à chaque rang."""
    obligatoires, facultatives = TYPES[sorte]
    toutes = obligatoires + facultatives
    connues = sorted({nom for listes in TYPES.values() for noms in listes for nom in noms})
    cas = [demande(sorte, obligatoires), demande(sorte, toutes), demande(sorte, toutes, 10)]
    cas += [demande(sorte, [nom for nom in toutes if nom != otee]) for otee in toutes]
    cas += [demande(sorte, [*obligatoires, ajoutee]) for ajoutee in connues]
    cas += [demande(sorte, toutes)[::-1], [], demande(sorte, [*toutes, "INCONNUE"])]
    liste = demande(sorte, toutes, 3)
    cas += [liste[:n] + liste[n + 1:] for n in range(len(liste))]  # une seule ligne ôtée
    cas += [[*liste, (nom, rang, "X")] for nom in toutes for rang in ("004", "005")]  # une seule ligne en trop
    attendus = [rubriques_attendues(sorte, liste) for liste in cas]
    assert attendus[1] == attendus[2] == "0000"
    assert attendus[0] == ("3004" if sorte in ("MOD", "COR") else "0000")
    comparer([rub(sorte, liste) for liste in cas], attendus, cas)


@pytest.mark.regle("REF-RG-30")
def test_demandes_abimees_au_hasard():
    tirage = random.Random(30)
    cas = []
    for _ in range(4000):
        sorte = tirage.choice(list(TYPES))
        obligatoires, facultatives = TYPES[sorte]
        choisies = [nom for nom in facultatives if tirage.random() < 0.7]
        liste = demande(sorte, obligatoires + choisies, tirage.randint(1, 4))
        for _ in range(tirage.choice((0, 1, 1, 2))):
            if not liste:
                break
            place = tirage.randrange(len(liste))
            nom, rang, valeur = liste[place]
            match tirage.randrange(6):
                case 0:
                    del liste[place]
                case 1:
                    liste.insert(tirage.randrange(len(liste) + 1), (nom, rang, "Y"))
                case 2:
                    liste[place] = (nom, tirage.choice(("000", "002", "005", "", "1", " 01", "A01", "-01")), valeur)
                case 3:
                    liste[place] = (tirage.choice(("NOM", "TITUL", "ACCORD", "PIECE", "nom", "", " NOM")), rang, valeur)
                case 4:
                    liste[place] = (nom, rang, "")
                case 5:
                    tirage.shuffle(liste)
        cas.append((sorte, liste))
    attendus = [rubriques_attendues(*c) for c in cas]
    assert set(attendus) == {"0000", "3004", "3005", "3008"}
    comparer([rub(*c) for c in cas], attendus, cas)


@pytest.mark.regle("REF-RG-30")
def test_rubriques_limites():
    plein = demande("OUV", ["FORME", "CONVDATE"]) + demande("OUV", ["TITUL", "TYPECLI"], 149)
    assert len(plein) == RUBRIQUES
    trop = [*plein, ("BILAN", "001", "X")]
    cas = [rub("OUV", plein), rub("OUV", trop), rub("OUV", plein[:-1]), rub("OUV", plein, nombre="99999"),
           rub("CLF", [("COMPTE", "001", " " * 99 + "X")]), rub("", []), rub("XXX", []), rub("ouv", []),
           rub("OUV", [], sens="V"), rub("XXX", [], sens="V"), rub("CLF", [("COMPTE", "001", "X")], sens="V"),
           rub("CLF", [], sens=""), rub("CLF", [], sens="X"), rub("CLF", [], nombre="    1")]
    assert reponses(cas) == ["0000", "3009", "3004", "3009", "0000", "3007", "3007", "3007", "0000", "3007", "3005",
                             "0033", "0033", "0033"]
