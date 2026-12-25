"""Les noms et les préfixes respectent la norme, et le contrôle voit chaque écart."""

import re
from pathlib import Path

import pytest

import normes

pytestmark = pytest.mark.technique("Normes communes, spécification du socle, section 12")

REGISTRE = normes.lire_registre()
SOURCES = sorted([*normes.RACINE.glob("src/**/*.cbl"), *normes.RACINE.glob("src/**/*.sqb"),
                  *normes.RACINE.glob("tests/cobol/*.cbl"), *normes.RACINE.glob("tests/acces/*.cbl")])
COPIES = sorted(normes.RACINE.glob("src/copy/*"))


def source(*lignes: str) -> str:
    return "\n".join("       " + ligne for ligne in lignes)


def test_le_registre_est_conforme():
    assert normes.ecarts_registre(REGISTRE) == []


def test_le_registre_liste_toutes_les_copies_du_depot():
    assert {c.stem for c in COPIES} == {ligne["copie"] for ligne in REGISTRE if ligne["depot"] == "BanqueDemo"}


@pytest.mark.parametrize("chemin", COPIES, ids=lambda c: c.name)
def test_copies(chemin):
    assert normes.ecarts_forme(chemin) + normes.ecarts_copie(chemin.stem, chemin.read_text(), REGISTRE) == []


@pytest.mark.parametrize("chemin", SOURCES, ids=lambda c: c.name)
def test_programmes(chemin):
    assert normes.ecarts_forme(chemin) + normes.ecarts_programme(chemin.stem, chemin.read_text(), REGISTRE) == []


def test_un_composant_appele_a_son_propre_objet():
    # Un programme principal n'est pas appelé : PGSOCACT se sert de DASOCACT, et de sa copie CPSOCACT.
    objets = [c.stem[2:] for c in SOURCES if c.stem[:2] in ("SP", "DA")]
    assert len(objets) == len(set(objets))


def test_un_prefixe_partage_est_vu():
    double = [*REGISTRE, {"copie": "CPSOCXXX", "prefixe": "SDAT", "depot": "BanqueDemo"}]
    assert normes.ecarts_registre(double) == ["SDAT : partagé par CPSOCDAT, CPSOCXXX"]


def test_une_copie_au_mauvais_prefixe_est_vue():
    copie = source("01  SDAT-PARMS.", "    05 VDT-DATE   PIC X(8).")
    assert normes.ecarts_copie("CPSOCDAT", copie, REGISTRE) == ["CPSOCDAT, VDT-DATE : préfixe différent du registre"]
    assert normes.ecarts_copie("CPSOCXXX", copie, REGISTRE) == ["CPSOCXXX : absente du registre"]


@pytest.mark.parametrize(("programme", "section", "donnee", "ecart"), [
    ("SPSOCXXX", "LOCAL-STORAGE", "01  W-ZONE  PIC X.", "préfixe inattendu en LOCAL-STORAGE"),
    ("PGSOCXXX", "WORKING-STORAGE", "01  L-ZONE  PIC X.", "préfixe inattendu en WORKING-STORAGE"),
    ("PGSOCXXX", "WORKING-STORAGE", "01  SDAT-ZONE  PIC X.", "préfixe d'une copie"),
    ("PGSOCXXX", "WORKING-STORAGE", "01  H-ZONE  PIC X.", "préfixe inattendu en WORKING-STORAGE"),
    ("PGSOCXXX", "LINKAGE", "01  ZONE  PIC X.", "préfixe inattendu en LINKAGE"),
    ("SPSOCXXX", "WORKING-STORAGE", "01  W-ZONE  PIC X.", "variable en WORKING-STORAGE d'un sous-programme"),
    ("PGSOCXXX", "WORKING-STORAGE", "01  W-T PIC X OCCURS 2 INDEXED BY W-I.", "un indice commence par IX-"),
])
def test_chaque_ecart_de_prefixe_est_vu(programme, section, donnee, ecart):
    texte = source("DATA DIVISION.", f"{section} SECTION.", donnee, "PROCEDURE DIVISION.")
    ecarts = normes.ecarts_programme(programme, texte, REGISTRE)
    assert len(ecarts) == 1 and ecart in ecarts[0]


def test_une_local_storage_de_programme_principal_est_vue():
    texte = source("DATA DIVISION.", "LOCAL-STORAGE SECTION.", "01  L-ZONE  PIC X.", "PROCEDURE DIVISION.")
    assert len(normes.ecarts_programme("PGSOCXXX", texte, REGISTRE)) == 1


def test_les_variables_hotes_portent_h():
    texte = source("DATA DIVISION.", "LOCAL-STORAGE SECTION.", "    EXEC SQL BEGIN DECLARE SECTION END-EXEC.",
                   "01  H-BON  PIC X.", "01  L-FAUX  PIC X.", "    EXEC SQL END DECLARE SECTION END-EXEC.",
                   "01  L-BON  PIC X.", "PROCEDURE DIVISION.")
    assert normes.ecarts_programme("DASOCXXX", texte, REGISTRE) == [
        "DASOCXXX, L-FAUX : préfixe inattendu en LOCAL-STORAGE"]


@pytest.mark.parametrize(("nom", "contenu", "ecart"), [
    ("SOCDATE.cbl", b"       PROGRAM-ID. SOCDATE.\n", "nom hors norme"),
    ("SPXYZXXX.cbl", b"       PROGRAM-ID. SPXYZXXX.\n", "nom hors norme"),
    ("SPSOCXXX.cbl", b"       PROGRAM-ID. SPSOCYYY.\n", "PROGRAM-ID"),
    ("CPSOCXXX.cpy", b"      * " + b"X" * 65 + b"\n", "plus de 72 colonnes"),
    ("CPSOCXXX.cpy", "      * é\n".encode(), "non ASCII"),
    ("CPSOCXXX.cpy", b"      * X\r\n", "fin de ligne Windows"),
])
def test_chaque_ecart_de_forme_est_vu(tmp_path, nom, contenu, ecart):
    (tmp_path / nom).write_bytes(contenu)
    ecarts = normes.ecarts_forme(tmp_path / nom)
    assert len(ecarts) == 1 and ecart in ecarts[0]


def test_un_autre_perimetre_suit_la_meme_norme(tmp_path):
    chemin = tmp_path / "SPREFXXX.cbl"
    chemin.write_bytes(b"       PROGRAM-ID. SPREFXXX.\n")
    assert normes.ecarts_forme(chemin) == []


def test_un_motif_a_deux_ou_quatre_chiffres():
    """Deux chiffres au socle, quatre dans les autres périmètres : le numéro de la règle, puis un ordre."""
    copie = source("01  RXXX-PARMS.", "    05 RXXX-RC  PIC 9(4).", "       88 RXXX-OK  VALUE 0000.",
                   "       88 RXXX-A  VALUE 0801 0802.", "       88 RXXX-B  VALUE 91.")
    assert normes.comptes_rendus(copie) == ["0000", "0801", "0802", "91"]


def test_un_compte_rendu_a_un_numero_unique():
    codes = [code for copie in COPIES for code in normes.comptes_rendus(copie.read_text()) if code.strip("0")]
    assert len(codes) > 40 and sorted({c for c in codes if codes.count(c) > 1}) == []


@pytest.mark.technique("Un fichier de tests Db2 oublié dans la CI ne serait jamais lancé, sans que rien ne le dise")
def test_chaque_serie_db2_est_dans_la_ci():
    racine = Path(__file__).resolve().parents[2]
    demandent_db2 = {
        c.stem
        for c in (racine / "tests/python").glob("test_*.py")
        if c.name != Path(__file__).name and re.search(r"SOC_DB2|banque_jetable", c.read_text(encoding="utf-8"))
    }
    assert "test_base" in demandent_db2
    lots = re.findall(r"^ {10}- (test_.*)$", (racine / ".github/workflows/ci.yml").read_text(encoding="utf-8"), re.M)
    assert sorted(" ".join(lots).split()) == sorted(demandent_db2)
    par_defaut = re.search(r"set -- (test_.*)", (racine / "tests/db2/series.sh").read_text(encoding="utf-8"))
    assert sorted(par_defaut[1].split()) == sorted(demandent_db2)
