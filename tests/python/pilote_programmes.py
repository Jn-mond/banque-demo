"""Lancement des programmes principaux avec leurs fichiers, et construction de la version à pannes.

La version à pannes remplace chaque module DA par un module de même nom, produit ici : il compte
les appels, échoue à celui que SOC_PANNE désigne, et sinon appelle le vrai module. Le programme
livré ne contient donc aucun code de test (conception, section 9).
"""

import itertools
import os
import subprocess
import time
from collections.abc import Callable
from datetime import date, timedelta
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
              AND L-PANNE NOT = 'V'
              CALL 'VRAI{objet}' USING S{objet}-PARMS SSQL-RESULTAT
           END-IF
           IF L-PANNE = 'V'
              SET SSQL-AUCUNE-LIGNE TO TRUE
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
#   V  ne trouve aucune ligne          L  pause de 13 secondes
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
       01  W-DUREE                  PIC 9(2).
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
           IF P-PANNE = 'P' OR 'L'
              MOVE 3 TO W-DUREE
              IF P-PANNE = 'L'
                 MOVE 12 TO W-DUREE
              END-IF
              MOVE 0 TO W-ECOULEES
              MOVE FUNCTION CURRENT-DATE TO W-HEURE
              MOVE W-SECONDE TO W-AVANT
              PERFORM UNTIL W-ECOULEES > W-DUREE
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
    """Un programme lancé avec ses fichiers. `fichiers` : nom DD -> contenu, None pour un fichier absent, ou
    un chemin pour un fichier que le programme écrit."""

    def __init__(self, executable: Path, base: str, dossier: Path, panne: str = "", **fichiers: bytes | Path | None):
        compte, mot = os.environ.get("SOC_COMPTE", ""), os.environ.get("SOC_MOT", "")
        fichiers = {"SOCCNX": f"{base:8}{compte:8}{mot:64}".encode(), **fichiers}
        env = acces.environnement()
        for nom, contenu in fichiers.items():
            chemin = dossier / f"{nom}.{time.perf_counter_ns()}"
            if isinstance(contenu, Path):
                chemin = contenu
            elif contenu is not None:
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


# --- La banque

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
UNION ALL SELECT 'JOU ' CONCAT CHAR(JOU_DATE, ISO) CONCAT ' ' CONCAT CHAR(JOU_SUIVANTE, ISO) FROM SOC.TBSOCJOU
UNION ALL SELECT 'ECR ' CONCAT ECR_CONTRAT CONCAT CHAR(ECR_NUMERO) FROM SOC.TBSOCECR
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


class Banque:
    """Lance le programme, et tient le numéro d'envoi de chaque émetteur : un envoi refusé reste attendu."""

    def __init__(self, dossier: Path, base: str):
        self.dossier, self.base = dossier, base
        self.numeros, self.cles = {}, itertools.count(1)
        self.executable = self.a_pannes = None

    def lancer(self, contenu: bytes | None, panne: str = "", base: str | None = None, **fichiers) -> Lancement:
        executable = self.a_pannes if panne else self.executable
        return Lancement(
            executable, self.base if base is None else base, self.dossier, panne, SOCDEM=contenu, **fichiers
        )

    def fichier(self, *corps: str, emetteur="VIR", **champs) -> bytes:
        numero = self.numeros.get(emetteur, 0) + 1
        return octets(entete(**{"numero": numero, "emetteur": emetteur, **champs}), *corps, fin(len(corps)))

    def envoyer(self, *corps: str, emetteur="VIR", panne="", **champs) -> Compte:
        compte = self.lancer(self.fichier(*corps, emetteur=emetteur, **champs), panne).compte()
        if compte.code in (0, 4):
            self.numeros[emetteur] = self.numeros.get(emetteur, 0) + 1
        return compte

    def cle(self) -> str:
        return f"C{next(self.cles)}"

    def demander(self, genre: str, *details: str, **champs) -> Compte:
        return self.envoyer(action(genre=genre, **{"cle": self.cle(), **champs}), *details)

    def valider(self, genre: str, reference: str, panne="", **champs) -> Compte:
        champs = {"agent": "AGT002", "cle": self.cle(), **champs}
        return self.envoyer(action("V", genre=genre, ref=reference, **champs), panne=panne)

    def appliquer(self, genre: str, *details: str) -> None:
        """Demande et validation, sans refus."""
        demande = self.demander(genre, *details)
        assert demande.code in (0, 4), demande
        validation = self.valider(genre, demande.reference)
        assert validation.code in (0, 4), validation


def echouer_partout(etat: Callable[[], list[str]], lancer: Callable[[str], Lancement]) -> Compte:
    """Le programme échoue à chaque appel de la base, l'un après l'autre : code 12, et rien n'a changé."""
    avant = etat()
    nombre = 0
    for numero in itertools.count(1):
        compte = lancer(f"E{numero:05}").compte()
        if compte.appels < numero:
            break
        nombre += 1
        # Seule la déconnexion, une fois tout validé, peut échouer sans rien changer au résultat.
        if compte.code != 12:
            assert compte.appels == numero, (numero, compte)
            return compte
        # V : verrou de la journée, validation de l'action, et surtout validation finale. F : fin du passage.
        if numero > 2 and any(f"APPEL {numero:05} {f}" in compte.lignes for f in "VF"):
            assert etat() == avant, numero
    raise AssertionError(f"la fin normale n'a jamais été atteinte en {nombre} appels")
