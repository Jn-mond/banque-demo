"""Les JCL correspondent aux programmes, et le contrôle voit chaque écart. Ils ne sont pas exécutés."""

import pytest

import jcl

pytestmark = pytest.mark.technique("JCL de référence, non exécutés : leur accord avec les programmes est contrôlé")

TRAVAUX = sorted((jcl.RACINE / "jcl").glob("*"))
FERMETURE = jcl.RACINE / "jcl/SOCJ0100.jcl"


@pytest.mark.parametrize("chemin", TRAVAUX, ids=lambda c: c.name)
def test_travaux(chemin):
    assert jcl.ecarts(chemin.name, chemin.read_bytes()) == []


def test_chaque_programme_a_son_travail():
    lances = {etape.programme for c in TRAVAUX for etape in jcl.etapes(c.read_text(encoding="ascii"))}
    assert {c.stem for c in (jcl.RACINE / "src/batch").glob("*.cbl")} <= lances


@pytest.mark.parametrize(
    ("avant", "apres", "ecart"),
    [
        ("//SOCJ0100 JOB", "//SOCJ0101 JOB", "nom du travail"),
        ("NON EXECUTE", "EXECUTE", "mention NON EXECUTE"),
        ("//SOCPRM   DD", "//SOCPRN   DD", "STEP010 : SOCPRM absent"),
        ("//SOCPRM   DD", "//SOCPRM   DD DUMMY\n//SOCXXX   DD", "STEP010 : SOCXXX inconnu"),
        ("PROGRAM(PGSOCFER)", "PROGRAM(PGSOCXXX)", "PGSOCXXX : programme absent"),
        (
            "//STEP020  EXEC PGM=IKJEFT1B,DYNAMNBR=20,COND=(4,LT)",
            "//STEP020  EXEC PGM=IKJEFT1B,DYNAMNBR=20",
            "STEP020 : sans COND=(4,LT)",
        ),
        ("//STEP040  EXEC PGM=SORT,PARM='ABEND'", "//STEP040  EXEC PGM=SORT", "STEP040 : fichier catalogué sans ABEND"),
        (
            "DSN=&HLQ..CALENDRIER(+1),DISP=(NEW,CATLG,DELETE)",
            "DSN=&HLQ..CALENDRIER(+1),DISP=(NEW,CATLG)",
            "STEP040 : SORTOUT sans DELETE",
        ),
        (
            "//SOCJOU   DD DSN=&&SOCJOU,DISP=(NEW,PASS)",
            "//SOCJOU   DD DSN=&HLQ..JOURNEE(+1),DISP=(NEW,CATLG,DELETE)",
            "STEP020 : fichier catalogué sans ABEND",
        ),
        (
            "//SOCJOU   DD DSN=&&SOCJOU,DISP=(NEW,PASS)",
            "//SOCJOU   DD DSN=&&SOCJOX,DISP=(NEW,PASS)",
            "STEP030 : &&SOCJOU lu avant d'être créé",
        ),
        ("//STEP030", "//STEP020", "STEP020 : étape en double"),
        ("//SYSUDUMP DD SYSOUT=*", "//SYSUDUMP DD SYSOUT=*" + " " * 50, "plus de 71 colonnes"),
        ("FERMETURE", "FERMÉTURE", "caractère non ASCII"),
    ],
)
def test_chaque_ecart_est_vu(avant, apres, ecart):
    texte = FERMETURE.read_text(encoding="ascii")
    assert avant in texte
    ecarts = jcl.ecarts("SOCJ0100.jcl", texte.replace(avant, apres, 1).encode())
    assert any(ecart in e for e in ecarts), ecarts


def test_une_longueur_differente_est_vue():
    texte = FERMETURE.read_text(encoding="ascii").replace("LRECL=80", "LRECL=81")
    ecarts = jcl.ecarts("SOCJ0100.jcl", texte.encode())
    assert "SOCJ0100, STEP020 : SOCJOU, LRECL 81 au lieu de 80" in ecarts

@pytest.mark.parametrize(("nom", "refuse"), [("REFJ0100", False), ("XYZJ0100", True), ("SOCJ010", True)])
def test_le_nom_du_travail_porte_son_perimetre(nom, refuse):
    texte = FERMETURE.read_text(encoding="ascii").replace("//SOCJ0100 JOB", f"//{nom} JOB")
    assert jcl.ecarts(f"{nom}.jcl", texte.encode()) == ([f"{nom}, nom du fichier hors norme"] if refuse else [])
