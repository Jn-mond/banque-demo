"""Lancement des programmes principaux avec leurs fichiers, et construction de la version à pannes.

La version à pannes remplace chaque module DA par un module de même nom, produit ici : il compte
les appels, échoue à celui que SOC_PANNE désigne, et sinon appelle le vrai module. Le programme
livré ne contient donc aucun code de test (conception, section 9).
"""

import os
import subprocess
import time
from pathlib import Path
from typing import NamedTuple

import acces

RELAIS = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. DASOC{objet}.
       DATA DIVISION.
       LOCAL-STORAGE SECTION.
       01  L-PANNE                  PIC X(1).
       LINKAGE SECTION.
       COPY CPSOC{objet}.
       COPY CPSOCSQL.
       PROCEDURE DIVISION USING S{objet}-PARMS SSQL-RESULTAT.
       0000-PRINCIPAL.
           CALL 'COMPTEUR' USING S{objet}-PARMS L-PANNE
           IF L-PANNE NOT = 'E' AND L-PANNE NOT = 'C'
              CALL 'VRAI{objet}' USING S{objet}-PARMS SSQL-RESULTAT
           END-IF
           IF L-PANNE = 'E' OR 'A' OR 'C'
              SET SSQL-KO TO TRUE
              MOVE -911 TO SSQL-CODE
              MOVE '40001' TO SSQL-ETAT
           END-IF
           GOBACK.
"""
# SOC_PANNE : une lettre, puis le numéro de l'appel visé.
#   E  échoue sans rien faire          A  fait le travail, puis dit avoir échoué
#   P  pause de 4 secondes             C  coupure : tous échouent à partir de là
#   N  rien
# Chaque appel compté est affiché. D'une suite d'appels de la même fonction, seuls les trois
# premiers comptent : relire 4 000 jours de calendrier est un seul endroit du programme.
COMPTEUR = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. COMPTEUR.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-NOMBRE                 PIC 9(5) VALUE 0.
       01  W-SUITE                  PIC 9(9) VALUE 0.
       01  W-FONCTION               PIC X(1) VALUE SPACE.
       01  W-ORDRE.
           05 W-GENRE               PIC X(1).
           05 W-CIBLE               PIC 9(5).
       01  W-HEURE.
           05 FILLER                PIC X(12).
           05 W-SECONDE             PIC 9(2).
           05 FILLER                PIC X(7).
       01  W-AVANT                  PIC 9(2).
       01  W-ECOULEES               PIC 9(2).
       LINKAGE SECTION.
       01  P-FONCTION               PIC X(1).
       01  P-PANNE                  PIC X(1).
       PROCEDURE DIVISION USING P-FONCTION P-PANNE.
       0000-PRINCIPAL.
           ACCEPT W-ORDRE FROM ENVIRONMENT "SOC_PANNE"
           MOVE SPACE TO P-PANNE
           IF P-FONCTION = W-FONCTION
              ADD 1 TO W-SUITE
           ELSE
              MOVE 1 TO W-SUITE
              MOVE P-FONCTION TO W-FONCTION
           END-IF
           IF W-SUITE < 4
              ADD 1 TO W-NOMBRE
              DISPLAY 'APPEL ' W-NOMBRE ' ' P-FONCTION
           END-IF
           IF (W-NOMBRE = W-CIBLE AND W-SUITE < 4)
              OR (W-GENRE = 'C' AND W-NOMBRE > W-CIBLE)
              MOVE W-GENRE TO P-PANNE
           END-IF
           IF P-PANNE = 'P'
              MOVE 0 TO W-ECOULEES
              MOVE FUNCTION CURRENT-DATE TO W-HEURE
              MOVE W-SECONDE TO W-AVANT
              PERFORM UNTIL W-ECOULEES > 3
                 MOVE FUNCTION CURRENT-DATE TO W-HEURE
                 IF W-SECONDE NOT = W-AVANT
                    MOVE W-SECONDE TO W-AVANT
                    ADD 1 TO W-ECOULEES
                 END-IF
              END-PERFORM
           END-IF
           GOBACK.
"""


def construire_avec_pannes(programme: Path, modules: list[Path], dossier: Path) -> Path:
    """`modules` : les .cbl produits par Db2. Ils sont renommés VRAIxxx, et un relais prend leur nom."""
    dossier.mkdir()
    sources = []
    for module in modules:
        objet = module.stem[-3:]
        texte = module.read_text(encoding="iso8859-15")
        assert texte.count(f"PROGRAM-ID. DASOC{objet}.") == 1
        texte = texte.replace(f"PROGRAM-ID. DASOC{objet}.", f"PROGRAM-ID. VRAI{objet}.")
        for nom, contenu in ((f"VRAI{objet}", texte), (f"DASOC{objet}", RELAIS.format(objet=objet))):
            sources.append(dossier / f"{nom}.cbl")
            sources[-1].write_text(contenu, encoding="iso8859-15", newline="\n")
    sources.append(dossier / "COMPTEUR.cbl")
    sources[-1].write_text(COMPTEUR, encoding="ascii", newline="\n")
    return acces.compiler(programme, sources, dossier)


# --- Le contrat DEMANDE 1.0


def entete(numero=1, emetteur="VIR", date="20261223", contrat="DEMANDE", version="01.00", reserve="") -> str:
    return f"0{contrat:10}{version}{emetteur:3}{date}{numero:09}{reserve}"


def action(sens="D", genre="PAR", agent="AGT001", cle="A1", ref="", reserve="") -> str:
    return f"1{sens}{genre:3}{agent:6}{cle:35}{ref:21}{reserve}"


def detail(date, valeur="", objet="", sens="A", reserve="") -> str:
    return f"2{sens}{objet:16}{date:8}{valeur:50}{reserve}"


def fin(nombre: int, total="+" + "0" * 17) -> str:
    return f"9{nombre:09}{total}"


def octets(*lignes: str) -> bytes:
    """Enregistrements de 120 caractères, sans séparateur."""
    assert all(len(ligne) <= 120 for ligne in lignes), lignes
    return "".join(f"{ligne:120}" for ligne in lignes).encode("iso8859-15")


class Compte(NamedTuple):
    """Ce que rend un programme : son code retour, et ce qu'il a écrit."""

    code: int
    lignes: list[str]

    @property
    def motif(self) -> str:
        return next((ligne.split("MOTIF ")[1][:2] for ligne in self.lignes if "MOTIF " in ligne), "")

    @property
    def reference(self) -> str:
        return next((ligne.split("REFERENCE ")[1].strip() for ligne in self.lignes if "REFERENCE " in ligne), "")

    @property
    def appels(self) -> int:
        return sum(ligne.startswith("APPEL ") for ligne in self.lignes)


class Lancement:
    """Un programme lancé avec ses fichiers. `fichiers` : nom DD -> contenu, ou None pour un fichier absent."""

    def __init__(self, executable: Path, base: str, dossier: Path, panne: str = "", **fichiers: bytes | None):
        compte, mot = os.environ.get("SOC_COMPTE", ""), os.environ.get("SOC_MOT", "")
        fichiers = {"SOCCNX": f"{base:8}{compte:8}{mot:64}".encode(), **fichiers}
        env = acces.environnement()
        for nom, contenu in fichiers.items():
            chemin = dossier / f"{nom}.{time.perf_counter_ns()}"
            if contenu is not None:
                chemin.write_bytes(contenu)
            env[f"dd_{nom}"] = str(chemin)
        if panne:
            env["SOC_PANNE"] = panne
        self.processus = subprocess.Popen(
            [str(executable)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env
        )

    def compte(self) -> Compte:
        try:
            sortie, erreurs = self.processus.communicate(timeout=90)
        finally:
            self.processus.kill()
        assert not erreurs, erreurs[-600:]
        return Compte(self.processus.returncode, sortie.decode("iso8859-15").replace("\r", "").splitlines())
