"""Contrôle des noms et des préfixes COBOL (spécification du socle, section 12).

Chaque fonction rend la liste des écarts ; une liste vide veut dire conforme.
Le registre docs/PREFIXES.csv tient la liste des copies de toute la banque.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

from perimetres import CODES

RACINE = Path(__file__).resolve().parents[1]
NOM = re.compile(rf"(PG|SP|DA|CP|UT)({CODES})[A-Z0-9]{{3}}")
DONNEE = re.compile(r"(0[1-9]|[1-4]\d|77|88)\s+([A-Z0-9][A-Z0-9-]*)\s*(.*)", re.S)
SECTIONS = {"WORKING-STORAGE": ("W-",), "LOCAL-STORAGE": ("L-",), "LINKAGE": (), "FILE": ("F-",)}
# Écart connu de VirementSepa, à corriger en phase 3 (spécification, section 12).
PARTAGES_CONNUS = {"VIB": {"CPVIRIBA", "CPVIRIBT"}}


def lire_registre(chemin: Path = RACINE / "docs/PREFIXES.csv") -> list[dict[str, str]]:
    with open(chemin, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def prefixes(registre: list[dict[str, str]]) -> dict[str, set[str]]:
    """Préfixe -> copies qui l'emploient."""
    table: dict[str, set[str]] = {}
    for ligne in registre:
        for prefixe in ligne["prefixe"].split(","):
            table.setdefault(prefixe, set()).add(ligne["copie"])
    return table


def ecarts_registre(registre: list[dict[str, str]]) -> list[str]:
    copies = [ligne["copie"] for ligne in registre]
    ecarts = [f"{copie} : deux lignes" for copie in sorted(set(copies)) if copies.count(copie) > 1]
    for prefixe, utilisateurs in prefixes(registre).items():
        if len(prefixe) < 3:
            ecarts.append(f"{prefixe} : moins de 3 caractères")
        if len(utilisateurs) > 1 and utilisateurs != PARTAGES_CONNUS.get(prefixe):
            ecarts.append(f"{prefixe} : partagé par {', '.join(sorted(utilisateurs))}")
    return ecarts


def phrases(source: str) -> list[str]:
    """Phrases du source, sans commentaire ni littéral."""
    code = " ".join(ligne[7:72] for ligne in source.splitlines() if ligne[6:7] not in ("*", "/"))
    code = re.sub(r"'[^']*'", "''", code)
    return [phrase.strip() for phrase in re.split(r"\.(?=\s|$)", code) if phrase.strip()]


def ecarts_copie(nom: str, source: str, registre: list[dict[str, str]]) -> list[str]:
    attendus = [p for ligne in registre if ligne["copie"] == nom for p in ligne["prefixe"].split(",")]
    if not attendus:
        return [f"{nom} : absente du registre"]
    ecarts = []
    for phrase in phrases(source):
        donnee = DONNEE.fullmatch(phrase)
        if donnee and donnee[2] != "FILLER" and donnee[2].split("-")[0] not in attendus:
            ecarts.append(f"{nom}, {donnee[2]} : préfixe différent du registre")
    return ecarts


def ecarts_programme(nom: str, source: str, registre: list[dict[str, str]]) -> list[str]:
    """Règles 2 à 5 : chaque donnée porte le préfixe de sa section."""
    ecarts, section, echange, sous_redefinition = [], None, False, False
    reserves = set(prefixes(registre))
    sous_programme = nom[:2] in ("SP", "DA")
    for phrase in phrases(source):
        if re.match(r"PROCEDURE\s+DIVISION", phrase):
            break
        if entete := re.fullmatch(r"([A-Z-]+)\s+SECTION", phrase):
            section = entete[1]
            if section == "LOCAL-STORAGE" and nom[:2] in ("PG", "UT"):
                ecarts.append(f"{nom} : un programme principal n'a pas de LOCAL-STORAGE")
            continue
        if "DECLARE SECTION" in phrase:
            echange = "BEGIN" in phrase
            phrase = re.sub(r"EXEC SQL.*?END-EXEC", "", phrase).strip()
        donnee = DONNEE.fullmatch(phrase)
        if not donnee or section not in SECTIONS:
            continue
        niveau, champ, suite = donnee.groups()
        if niveau in ("01", "77"):
            sous_redefinition = "REDEFINES" in suite
        if champ == "FILLER":
            continue
        permis = ("H-",) if echange else SECTIONS[section]
        if section == "FILE":
            permis = ("F-",)
        if section == "WORKING-STORAGE" and not echange:
            permis = ("W-", "FS-")
        if champ.split("-")[0] in reserves:
            ecarts.append(f"{nom}, {champ} : préfixe d'une copie")
        elif not champ.startswith(permis):
            ecarts.append(f"{nom}, {champ} : préfixe inattendu en {section}")
        if (sous_programme and section == "WORKING-STORAGE" and "PIC" in suite.split()
                and "VALUE" not in suite.split() and not sous_redefinition):
            ecarts.append(f"{nom}, {champ} : variable en WORKING-STORAGE d'un sous-programme")
        for index in re.findall(r"INDEXED\s+BY\s+([A-Z0-9-]+)", suite):
            if not index.startswith("IX-"):
                ecarts.append(f"{nom}, {index} : un indice commence par IX-")
    return ecarts


def ecarts_forme(chemin: Path) -> list[str]:
    """Nom du composant, PROGRAM-ID, colonnes et caractères."""
    nom, octets, ecarts = chemin.stem, chemin.read_bytes(), []
    if not NOM.fullmatch(nom):
        ecarts.append(f"{nom} : nom hors norme")
    if not octets.isascii():
        ecarts.append(f"{nom} : caractère non ASCII")
    if b"\t" in octets or b"\r" in octets:
        ecarts.append(f"{nom} : tabulation ou fin de ligne Windows")
    lignes = octets.decode("ascii", "replace").splitlines()
    ecarts += [f"{nom}, ligne {n} : plus de 72 colonnes" for n, ligne in enumerate(lignes, 1) if len(ligne) > 72]
    if chemin.suffix != ".cpy":
        identifiant = re.search(r"PROGRAM-ID\.\s+([A-Z0-9]+)\.", "\n".join(lignes))
        if not identifiant or identifiant[1] != nom:
            ecarts.append(f"{nom} : PROGRAM-ID différent du nom du fichier")
    return ecarts


def comptes_rendus(copie: str) -> list[str]:
    """Valeurs des niveaux 88 du compte rendu (zone dont le nom finit par -RC) : deux ou quatre chiffres."""
    codes, dans_le_compte_rendu = [], False
    for phrase in phrases(copie):
        donnee = DONNEE.fullmatch(phrase)
        if donnee and donnee[1] != "88":
            dans_le_compte_rendu = donnee[2].endswith("-RC")
        elif donnee and dans_le_compte_rendu:
            codes += re.findall(r"\b(?:\d\d){1,2}\b", donnee[3])
    return codes
