"""Règles des personnes, comparées à un calcul indépendant."""

import random
import re
import string
import unicodedata
from calendar import monthrange
from datetime import date, timedelta
from itertools import product

import pytest

from pilote_ref import ADRESSE, COMPTABLE, EXTRAIT, PASSEPORT, PERSONNE, SOCIETE, appel, ide, jus, reponse, reponses

SIGNES = " !\"#$%&'()*+,-./:;=?@_°€"
OCTETS = [bytes([n]) for n in range(256)]


def lettre(caractere: str) -> bool:
    return unicodedata.category(caractere) in ("Lu", "Ll") and caractere != "µ"


def admis(octet: bytes) -> bool:
    caractere = octet.decode("iso8859-15")
    return lettre(caractere) or caractere in string.digits or caractere in SIGNES


def jours(debut: date, fin: date) -> list[date]:
    return [debut + timedelta(days=n) for n in range((fin - debut).days + 1)]


def dans(jour: date, mois: int) -> date:
    """Même jour, tant de mois plus tard. S'il n'existe pas : le premier jour du mois suivant."""
    annees, reste = divmod(jour.month - 1 + mois, 12)
    annee, arrivee = jour.year + annees, reste + 1
    if jour.day <= monthrange(annee, arrivee)[1]:
        return date(annee, arrivee, jour.day)
    return date(annee, arrivee + 1, 1)


# --- Caractères et longueurs


@pytest.mark.regle("REF-RG-10")
def test_les_256_octets():
    for fonction, zone in (({"fonction": "T", "maxi": "070"}, "texte"), (PERSONNE, "nom"), (ADRESSE, "rue")):
        lues = reponses([ide(fonction, **{zone: b"A" + octet + b"A"}) for octet in OCTETS])
        assert lues == ["0000" if admis(octet) else "1002" for octet in OCTETS], zone


@pytest.mark.regle("REF-RG-10")
def test_un_texte_en_utf_8_est_reconnu():
    """Certains octets d'un texte en UTF-8 sont aussi des lettres en ISO 8859-15 : è devient à tilde, s caron."""
    portes = [o.decode("iso8859-15") for o in OCTETS if admis(o) and ord(o.decode("iso8859-15")) > 127]
    assert len(portes) == 71
    textes = [*portes, "ł", "Ł", "на", "佼", "Hélène", "Łódź", "10 €"]
    lues = reponses([ide(PERSONNE, nom=b"A" + texte.encode("utf-8")) for texte in textes])
    assert dict(zip(textes, lues, strict=True)) == dict.fromkeys(textes, "1002")


@pytest.mark.regle("REF-RG-10")
def test_une_suite_d_octets_en_utf_8_est_refusee_partout():
    suite = re.compile(rb"[\xC2-\xDF][\x80-\xBF]|[\xE0-\xF4][\x80-\xBF]{2}")
    hauts = [o for o in OCTETS if admis(o) and o[0] > 127]
    textes = [texte for a, b in product(hauts, hauts) for texte in (a + b + b"A", b"A" * 68 + a + b)]
    textes += [a + b + c for a in hauts if a[0] >= 0xDF for b, c in product(hauts[:9], hauts[:12])]
    lues = reponses([ide({"fonction": "T", "maxi": "070"}, texte=texte) for texte in textes])
    ecarts = [(t, lu) for t, lu in zip(textes, lues, strict=True) if lu != ("1002" if suite.search(t) else "0000")]
    assert ecarts == []


@pytest.mark.regle("REF-RG-10")
@pytest.mark.parametrize(("modele", "zone", "maxi"), [
    (PERSONNE, "nom", 70), (PERSONNE, "prenoms", 70), (PERSONNE, "commune", 70), (SOCIETE, "denomination", 70),
    (SOCIETE, "forme", 35), (ADRESSE, "numero", 16), (ADRESSE, "rue", 70), (ADRESSE, "postal", 16),
    (ADRESSE, "ville", 35), ({"fonction": "T", "maxi": "035"}, "texte", 35),
    ({"fonction": "T", "maxi": "001"}, "texte", 1),
])
def test_longueurs(modele, zone, maxi):
    textes = ["É" * maxi, "É" * (maxi + 1), "É" * 100, "É" + " " * 98 + "É"]
    assert reponses([ide(modele, **{zone: texte}) for texte in textes]) == ["0000", "1001", "1001", "1001"]


@pytest.mark.regle("REF-RG-10")
def test_une_valeur_est_cadree_a_gauche():
    cas = [ide(PERSONNE, nom=" Lefevre"), ide(ADRESSE, rue=" rue X"), ide(ADRESSE, ville=" Lyon"),
           ide({"fonction": "T", "maxi": "070"}, texte=" X"), ide(PERSONNE, nom="Le  Fevre")]
    assert reponses(cas) == ["1002"] * 4 + ["0000"]


@pytest.mark.regle("REF-RG-10")
def test_pays():
    bons = ["FR", "BE", "AZ", "ZA"]
    faux = ["fr", "F", "FRA", "F1", " F", "F R", "ÉR", "FR  X", "--"]
    attendus = ["0000"] * len(bons) + ["1004"] * len(faux)
    for modele, zone in ((PERSONNE, "pays_naissance"), (ADRESSE, "pays"), ({"fonction": "C"}, "pays")):
        assert reponses([ide(modele, **{zone: pays}) for pays in bons + faux]) == attendus, zone


# --- Identité


@pytest.mark.regle("REF-RG-02", "REF-RG-03", "REF-RG-10")
@pytest.mark.parametrize(("modele", "obligatoires", "motif"), [
    (PERSONNE, ("nom", "prenoms", "naissance", "commune", "pays_naissance"), "0201"),
    (SOCIETE, ("denomination", "forme", "siren"), "0301"), (ADRESSE, ("ville", "pays"), "1003"),
])
def test_chaque_donnee_absente(modele, obligatoires, motif):
    assert reponses([ide(modele)]) == ["0000"]
    assert reponses([ide(modele, **{zone: ""}) for zone in obligatoires]) == [motif] * len(obligatoires)
    textes = [z for z in obligatoires if z not in ("naissance", "siren") and not z.startswith("pays")]
    assert reponses([ide(modele, **{zone: signes}) for zone in textes for signes in ("-", "'- .", "€")]) == [
        motif] * 3 * len(textes)


@pytest.mark.regle("REF-RG-02", "REF-RG-03", "REF-RG-10")
def test_donnees_facultatives():
    assert reponses([ide(ADRESSE, numero="", rue="", postal=""), ide(ADRESSE, numero="-"),
                     ide(PERSONNE, siren="999999907"), ide(PERSONNE, siren="999999908"),
                     ide(PERSONNE, siren="99999990"),
                     ide(SOCIETE, siren="999999908"), ide(SOCIETE, siren="9999999070"),
                     ide(SOCIETE, denomination="3")]) == [
        "0000", "0000", "0000", "0302", "0303", "0302", "0303", "0000"]


@pytest.mark.regle("REF-RG-02")
def test_date_de_naissance():
    cas = {"19880229": "0000", "19870229": "0202", "20261223": "0000", "20261224": "0202", "16010101": "0000",
           "16001231": "0202", "1990071": "0202", "199007140": "0202", "19900714 X": "0202", "14/07/90": "0202",
           " 19900714": "0202", "00000000": "0202"}
    assert reponses([ide(PERSONNE, naissance=jour) for jour in cas]) == list(cas.values())


@pytest.mark.regle("REF-RG-02", "REF-RG-03", "REF-RG-05", "REF-RG-10")
def test_le_premier_ecart_est_rendu():
    long, refuse = "X" * 71, "<"
    cas = [(ide(PERSONNE, nom=refuse, prenoms=long), "1002"), (ide(PERSONNE, nom=long, prenoms=refuse), "1001"),
           (ide(PERSONNE, prenoms=refuse, naissance="0", commune=long), "1002"),
           (ide(PERSONNE, naissance="0", commune="", siren="1"), "0202"),
           (ide(PERSONNE, commune=refuse, pays_naissance="X"), "1002"),
           (ide(PERSONNE, pays_naissance="X", siren="1"), "1004"),
           (ide(SOCIETE, denomination=refuse, forme=long, siren=""), "1002"),
           (ide(SOCIETE, forme="", siren="1"), "0301"),
           (ide(ADRESSE, numero=refuse, rue=long, postal=long), "1002"), (ide(ADRESSE, postal=long, ville=""), "1001"),
           (ide(ADRESSE, ville=refuse, pays=""), "1002"), (jus(PASSEPORT, type="X", numero=""), "0504"),
           (jus(PASSEPORT, type="X", numero=refuse), "0503"), (jus(PASSEPORT, numero=refuse, pays="X"), "1002"),
           (jus(PASSEPORT, pays="X", date="0"), "1004")]
    assert reponses([un_appel for un_appel, _ in cas]) == [motif for _, motif in cas]


@pytest.mark.regle("REF-RG-02")
def test_appels_impossibles():
    texte = {"fonction": "T", "texte": "X"}
    cas = [ide(PERSONNE, comptable="20261232"), ide(PERSONNE, comptable=""), ide(PERSONNE, fonction="X"),
           ide(PERSONNE, fonction=""), ide(texte, maxi="000"), ide(texte, maxi="071"), ide(texte, maxi="")]
    assert reponses(cas) == ["0026"] * len(cas)
    assert reponses([ide(texte, texte="", maxi="070"), ide(texte, texte="-", maxi="070"),
                     ide({"fonction": "C"}, pays="")]) == ["1005", "1005", "1004"]


# --- SIREN


def siren_juste(texte: str) -> bool:
    chiffres = [int(c) for c in reversed(texte)]
    return sum(c if rang % 2 == 0 else sum(divmod(2 * c, 10)) for rang, c in enumerate(chiffres)) % 10 == 0


@pytest.mark.regle("REF-RG-03")
def test_cle_du_siren():
    tirage = random.Random(3)
    sirens = [f"{tirage.randrange(1, 10**9):09}" for _ in range(10_000)] + [f"{n:09}" for n in range(1, 200)]
    justes = [s for s in sirens if siren_juste(s)]
    assert len(justes) > 900
    # Un seul chiffre changé : toujours vu.
    sirens += [s[:rang] + chiffre + s[rang + 1:] for s in justes[:60] for rang in range(9) for chiffre in "0123456789"]
    lues = reponses([appel("SIR", siren=s) for s in sirens])
    assert [(s, lu) for s, lu in zip(sirens, lues, strict=True) if lu != ("0000" if siren_juste(s) else "0302")] == []


@pytest.mark.regle("REF-RG-03")
@pytest.mark.parametrize("siren", ["", "99999990", "9999999070", "99999990A", " 99999990", "99999990 ", "999 999 907",
                                   "999999907 X", "-99999907", "000000000", "9999999" + "é0"])
def test_un_siren_a_neuf_chiffres(siren):
    """Neuf zéros ont une clé juste, mais ne désignent personne."""
    assert reponse("SIR", siren=siren) == "0303"


# --- Majorité


def majorite(naissance: date) -> date:
    return dans(naissance, 18 * 12)


@pytest.mark.regle("REF-RG-04")
def test_majorite_de_cent_ans_de_naissances():
    assert majorite(date(2008, 2, 29)) == date(2026, 3, 1)
    naissances = jours(date(1908, 1, 1), date(2008, 12, 31))
    appels = [appel("AGE", naissance=f"{n:%Y%m%d}", date=f"{majorite(n) - timedelta(days=ecart):%Y%m%d}")
              for n in naissances for ecart in (1, 0)]
    assert reponses(appels) == ["0401", "0000"] * len(naissances)


@pytest.mark.regle("REF-RG-04")
def test_age_loin_de_la_limite_et_appels_impossibles():
    cas = {("16010101", "99991231"): "0000", ("99991231", "99991231"): "0401", ("20261224", "20261223"): "0401",
           ("19870229", "20261223"): "0021", ("19900714", "20261232"): "0021", ("", "20261223"): "0021",
           ("19900714", ""): "0021"}
    assert reponses([appel("AGE", naissance=n, date=d) for n, d in cas]) == list(cas.values())


# --- Justificatif


@pytest.mark.regle("REF-RG-05")
def test_trois_mois_a_chaque_jour_de_neuf_ans():
    tous = [*jours(date(2023, 1, 1), date(2031, 12, 31)), *jours(date(1899, 11, 1), date(1900, 3, 31)),
            *jours(date(1999, 11, 1), date(2000, 3, 31))]
    lues = reponses([appel("DEL", fonction="E", date=f"{jour:%Y%m%d}") for jour in tous])
    assert lues == [f"0000 {dans(jour, 3):%Y%m%d}." for jour in tous]


@pytest.mark.regle("REF-RG-05")
def test_delais_impossibles():
    cas = [("E", "20270229"), ("E", ""), ("X", "20261223"), ("", "20261223"), ("E", "99991001")]
    assert reponses([appel("DEL", fonction=f, date=d) for f, d in cas]) == ["0023         ."] * len(cas)
    assert reponse("DEL", fonction="E", date="99990930") == "0000 99991230."


@pytest.mark.regle("REF-RG-05")
def test_age_de_l_extrait_a_chaque_jour_d_un_an():
    cas = [(v, v - timedelta(days=ecart)) for v in jours(date(2027, 1, 1), date(2028, 3, 31))
           for ecart in (-1, 0, *range(87, 95))]
    lues = reponses([jus(EXTRAIT, verification=f"{v:%Y%m%d}", date=f"{d:%Y%m%d}") for v, d in cas])
    attendus = ["0505" if d > v else "0000" if v < dans(d, 3) else "0502" for v, d in cas]
    assert [(c, lu, a) for c, lu, a in zip(cas, lues, attendus, strict=True) if lu != a] == []


@pytest.mark.regle("REF-RG-05")
def test_types_et_dates_des_pieces():
    types = {"CNI": "P", "PAS": "P", "TSE": "P", "EXT": "S", "XXX": "", "cni": "", "CNIX": "", " PAS": ""}
    modeles = {"P": PASSEPORT, "S": EXTRAIT}
    for (genre, modele), (piece, admis_pour) in product(modeles.items(), types.items()):
        assert reponses([jus(modele, type=piece)]) == ["0000" if genre == admis_pour else "0503"], (genre, piece)
    cas = {"20261223": "0000", "20261222": "0501", "20270229": "0506", "2031051": "0506", "203105100": "0506"}
    assert reponses([jus(PASSEPORT, date=jour) for jour in cas]) == list(cas.values())
    assert reponses([jus(EXTRAIT, date=jour) for jour in ("20260229", "2026120", "202612010")]) == ["0506"] * 3


@pytest.mark.regle("REF-RG-05", "REF-RG-10")
def test_justificatif_incomplet_ou_mal_ecrit():
    for modele in (PASSEPORT, EXTRAIT):
        assert reponses([jus(modele, **{zone: ""}) for zone in ("type", "numero", "pays", "date")]) == ["0504"] * 4
        cas = {("numero", "X" * 35): "0000", ("numero", "X" * 36): "1001", ("numero", "A<1"): "1002",
               ("numero", "--"): "0504", ("pays", "FRA"): "1004", ("pays", "fr"): "1004", ("genre", "X"): "0022",
               ("genre", ""): "0022", ("verification", "20261232"): "0022", ("verification", ""): "0022"}
        assert reponses([jus(modele, **{zone: valeur}) for zone, valeur in cas]) == list(cas.values())


# --- Comparaison de deux identités

IDENTITE = {"nom": "LEFÈVRE", "prenoms": "Anne-Marie", "naissance": "19900714", "commune": "Lyon", "pays": "FR"}
DOUBLES = {"œ": "OE", "æ": "AE", "ß": "SS", "þ": "TH", "ð": "D", "ø": "O"}


def simple(texte: str) -> str:
    """Écriture attendue, calculée avec Unicode."""
    texte = "".join(DOUBLES.get(c.lower(), c) for c in texte)
    nu = "".join(c for c in unicodedata.normalize("NFD", texte) if not unicodedata.combining(c))
    return " ".join(re.sub("[-']", " ", nu).upper().split())


def cle(**valeurs: str) -> str:
    v = {**IDENTITE, **valeurs}
    return (f"0000 {simple(v['nom']):140}{simple(v['prenoms']):140}{v['naissance']}{simple(v['commune']):140}"
            f"{v['pays']}  .")


@pytest.mark.regle("REF-RG-08")
def test_chaque_caractere_admis():
    caracteres = [o.decode("iso8859-15") for o in OCTETS if admis(o)]
    textes = [f"a{c}b{c}{c}c{c}" for c in caracteres]
    for zone in ("nom", "prenoms", "commune"):
        lues = reponses([appel("CLE", **{**IDENTITE, zone: texte}) for texte in textes])
        assert lues == [cle(**{zone: texte}) for texte in textes]


@pytest.mark.regle("REF-RG-08")
def test_deux_ecritures_d_un_meme_nom():
    memes = [("LEFÈVRE", "Lefevre"), ("Anne-Marie", "ANNE   MARIE"), ("Œuvrard", "OEUVRARD"), ("d'Arc", "D ARC"),
             ("Le Goff-", "le goff"), ("-Le Goff", "le goff"), ("'t Hooft", "T Hooft")]
    autres = [("D'Arc", "Darc"), ("Lefevre", "Lefebvre"), ("Anne-Marie", "Annemarie"), ("Martin", "Martin 2")]
    for paires, egales in ((memes, True), (autres, False)):
        for a, b in paires:
            lues = reponses([appel("CLE", **{**IDENTITE, "nom": nom}) for nom in (a, b)])
            assert (lues[0] == lues[1]) == egales, (a, b)


@pytest.mark.regle("REF-RG-08")
def test_chaque_donnee_compte_et_reste_a_sa_place():
    variantes = [{}, {"nom": "Lefevre Anne", "prenoms": "Marie"}, {"prenoms": "Anne"}, {"naissance": "19900715"},
                 {"commune": "Lyons"}, {"pays": "BE"}, {"nom": "Œ" * 70}, {"nom": "Œ" * 70, "prenoms": "Œ" * 70,
                                                                        "commune": "ß" * 70}]
    lues = reponses([appel("CLE", **{**IDENTITE, **v}) for v in variantes])
    assert lues == [cle(**v) for v in variantes] and len(set(lues)) == len(lues)


@pytest.mark.regle("REF-RG-08")
@pytest.mark.parametrize("vide", [{"nom": "-"}, {"nom": ""}, {"prenoms": "' '"}, {"commune": ""}, {"pays": ""},
                                  {"naissance": ""}, {"naissance": "1990071X"}])
def test_une_identite_incomplete_n_a_pas_de_cle(vide):
    assert reponse("CLE", **{**IDENTITE, **vide}) == f"0024 {'':432}."


# --- Type de client


def type_attendu(genre, siren, sorte, effectif, affaires, bilan) -> str:
    if sorte not in ("C", "M", "E") or (sorte == "C" and genre == "S"):
        return "0901"
    if sorte != "C" and genre == "P" and siren == "N":
        return "0901"
    if sorte == "C":
        return "0905" if effectif or affaires or bilan else "0000"
    if "faux" in (effectif, affaires, bilan):
        return "0904"
    if sorte == "E":
        return "0000"
    if not effectif or not (affaires or bilan):
        return "0902"
    montants = [float(m) for m in (affaires, bilan) if m]
    return "0000" if int(effectif) < 10 and min(montants) <= 2_000_000 else "0903"


@pytest.mark.regle("REF-RG-09")
def test_toutes_les_combinaisons_de_type():
    montants = ("", "0.00", "2000000.00", "2000000.01", "faux")
    cas = list(product("PS", "ON", ("C", "M", "E", "X", ""), ("", "0", "9", "10", "250", "faux"), montants, montants))
    noms = ("genre", "siren", "type", "effectif", "affaires", "bilan")
    lues = reponses([appel("TYP", **dict(zip(noms, c, strict=True))) for c in cas])
    assert [(c, lu) for c, lu in zip(cas, lues, strict=True) if lu != type_attendu(*c)] == []


@pytest.mark.regle("REF-RG-09")
def test_ecriture_des_chiffres():
    micro = {"genre": "S", "siren": "O", "type": "M", "effectif": "9", "affaires": "2000000.00"}
    cas = [({"effectif": "09"}, "0904"), ({"effectif": "-1"}, "0904"), ({"effectif": "9.5"}, "0904"),
           ({"effectif": "1000000000"}, "0904"), ({"effectif": "999999999"}, "0903"), ({"affaires": "2000000"}, "0904"),
           ({"affaires": "2 000 000.00"}, "0904"), ({"affaires": "2000000,00"}, "0904"),
           ({"affaires": "-0.01"}, "0904"), ({"bilan": "9999999999999.99"}, "0000"),
           ({"bilan": "10000000000000.00"}, "0904"),
           ({"effectif": "9" + " " * 60 + "0"}, "0904"), ({"type": "MM"}, "0901"), ({"type": "m"}, "0901"),
           ({"genre": "X"}, "0025"), ({"siren": ""}, "0025")]
    assert reponses([appel("TYP", **{**micro, **c}) for c, _ in cas]) == [motif for _, motif in cas]


@pytest.mark.regle("REF-RG-02")
def test_un_appel_ne_garde_rien_du_precedent():
    """Un refus, puis un appel juste : le second ne voit rien du premier."""
    cas = [ide(PERSONNE, nom="ł".encode()), ide(PERSONNE), jus(PASSEPORT, date="20200101"), jus(PASSEPORT),
           ide(ADRESSE, ville=""), ide(ADRESSE), appel("SIR", siren="1"), appel("SIR", siren="999999907"),
           appel("AGE", naissance=COMPTABLE, date=COMPTABLE), appel("AGE", naissance="19900714", date=COMPTABLE)]
    assert [lu == "0000" for lu in reponses(cas * 2)] == [False, True] * 10
