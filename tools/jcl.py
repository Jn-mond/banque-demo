"""Contrôle des JCL : ils ne sont pas exécutés, leur accord avec les programmes est donc vérifié ici.

Chaque programme reçoit ses fichiers, avec la bonne longueur. Un code retour de plus de 4 arrête la suite. Un
fichier n'est catalogué que par une copie qui finit en ABEND si elle échoue : sur z/OS, DELETE en troisième
position de DISP ne vaut que pour un ABEND, pas pour un code retour 12.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import NamedTuple

from perimetres import CODES

RACINE = Path(__file__).resolve().parents[1]
SYSTEME = {"STEPLIB", "SYSTSPRT", "SYSTSIN", "SYSOUT", "SYSUDUMP"}


class Etape(NamedTuple):
    nom: str
    utilitaire: str
    options: str
    # Nom DD -> paramètres, sur une seule ligne.
    fichiers: dict[str, str]
    programme: str


def instructions(texte: str) -> list[tuple[str, str, str]]:
    """Nom, opération, paramètres de chaque instruction. Commentaires et données en ligne sont à part."""
    trouvees: list[tuple[str, str, str]] = []
    for ligne in texte.splitlines():
        if ligne.startswith("//*") or ligne.startswith("/*"):
            continue
        if not ligne.startswith("//"):
            trouvees.append(("", "DONNEE", ligne.strip()))
        elif trouvees and trouvees[-1][2].endswith(",") and trouvees[-1][1] != "DONNEE":
            nom, operation, debut = trouvees[-1]
            trouvees[-1] = (nom, operation, debut + ligne[2:].strip())
        elif mots := re.match(r"//(\S*)\s+(\S+)\s*(.*)", ligne):
            trouvees.append((mots[1], mots[2], mots[3].strip()))
    return trouvees


def etapes(texte: str) -> list[Etape]:
    liste: list[Etape] = []
    for nom, operation, suite in instructions(texte):
        if operation == "EXEC":
            utilitaire = re.match(r"PGM=(\w+)", suite)
            liste.append(Etape(nom, utilitaire[1] if utilitaire else "", suite, {}, ""))
        elif operation == "DD" and liste and nom:
            liste[-1].fichiers[nom] = suite
        elif operation == "DONNEE" and liste and (lance := re.match(r"RUN PROGRAM\((\w+)\)", suite)):
            liste[-1] = liste[-1]._replace(programme=lance[1])
    return liste


def fichiers_du_programme(programme: str) -> dict[str, int]:
    """Nom DD -> longueur d'enregistrement, lus dans le source."""
    source = (RACINE / f"src/batch/{programme}.cbl").read_text(encoding="ascii")
    longueurs = dict(re.findall(r"FD\s+(F-\w+)[^.]*?RECORD\s+CONTAINS\s+(\d+)", source))
    return {dd: int(longueurs[f]) for f, dd in re.findall(r"SELECT\s+(F-\w+)\s+ASSIGN\s+TO\s+(\w+)", source)}


def ecarts_programme(etape: Etape) -> list[str]:
    if not (RACINE / f"src/batch/{etape.programme}.cbl").exists():
        return [f"{etape.programme} : programme absent"]
    attendus = fichiers_du_programme(etape.programme)
    ecarts = [f"{dd} absent" for dd in attendus if dd not in etape.fichiers]
    ecarts += [f"{dd} inconnu" for dd in etape.fichiers if dd not in attendus and dd not in SYSTEME]
    for dd, longueur in attendus.items():
        ecrite = re.search(r"LRECL=(\d+)", etape.fichiers.get(dd, ""))
        if ecrite and int(ecrite[1]) != longueur:
            ecarts.append(f"{dd}, LRECL {ecrite[1]} au lieu de {longueur}")
    return ecarts


def ecarts(fichier: str, contenu: bytes) -> list[str]:
    travail, liste = Path(fichier).stem, []
    if not re.fullmatch(rf"(?:{CODES})J\d{{4}}\.jcl", fichier):
        liste.append("nom du fichier hors norme")
    if not contenu.isascii():
        liste.append("caractère non ASCII")
    if b"\t" in contenu or b"\r" in contenu:
        liste.append("tabulation ou fin de ligne Windows")
    texte = contenu.decode("ascii", "replace")
    liste += [f"ligne {n} : plus de 71 colonnes" for n, li in enumerate(texte.splitlines(), 1) if len(li) > 71]
    if not texte.startswith(f"//{travail} JOB "):
        liste.append("nom du travail différent du nom du fichier")
    if "NON EXECUTE" not in texte:
        liste.append("mention NON EXECUTE absente")
    vues, crees = set(), set()
    for etape in etapes(texte):
        propres = [] if etape.nom not in vues else ["étape en double"]
        if vues and "COND=(4,LT)" not in etape.options:
            propres.append("sans COND=(4,LT)")
        vues.add(etape.nom)
        if etape.programme:
            propres += ecarts_programme(etape)
        elif etape.utilitaire not in ("SORT", "ICETOOL"):
            propres.append("aucun programme")
        for dd, suite in etape.fichiers.items():
            if "CATLG" in suite:
                if etape.utilitaire != "SORT" or "PARM='ABEND'" not in etape.options:
                    propres.append("fichier catalogué sans ABEND")
                if "DISP=(NEW,CATLG,DELETE)" not in suite:
                    propres.append(f"{dd} sans DELETE")
            if temporaire := re.search(r"DSN=(&&\w+)", suite):
                if "DISP=(NEW," in suite:
                    crees.add(temporaire[1])
                elif temporaire[1] not in crees:
                    propres.append(f"{temporaire[1]} lu avant d'être créé")
        liste += [f"{etape.nom} : {ecart}" for ecart in propres]
    return [f"{travail}, {ecart}" for ecart in liste]
