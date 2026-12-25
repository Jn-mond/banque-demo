"""Crée la base Db2 de la banque et y applique les scripts de sql/, dans l'ordre.

    python tools/base.py creer NOM       base vide, sans aucun droit pour PUBLIC
    python tools/base.py installer NOM   scripts manquants, une transaction chacun

La base est toujours nommée. DB2DBDFT est neutralisé : sinon, après un CONNECT
refusé, Db2 rattache en silence la base par défaut du poste.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from perimetres import CODES

RACINE = Path(__file__).resolve().parents[1]
NOM_BASE = re.compile(r"[A-Z][A-Z0-9]{0,7}")
NOM_SCRIPT = re.compile(rf"(?:{CODES})(\d{{3}})-[a-z-]+\.sql")
# Codes de sortie de db2 : 0 fait, 1 aucune ligne, 2 avertissement, 4 et plus erreur.
ERREUR = 4


class ErreurBase(RuntimeError):
    pass


def db2(texte: str, *options: str, depuis: Path | None = None) -> tuple[int, str]:
    """Lance des ordres dans une session neuve, refermée à la fin."""
    env = {**os.environ, "DB2DBDFT": "AUCUNE", "DB2CLP": "**$$**"}
    with tempfile.TemporaryDirectory() as dossier:
        fichier = Path(dossier, "ordres.sql")
        fichier.write_text(texte, encoding="ascii")
        try:
            fin = subprocess.run(["db2", *options, "-t", "-f", str(fichier)], env=env, capture_output=True,
                                 stdin=subprocess.DEVNULL, timeout=300, cwd=depuis)
        finally:
            # TERMINATE valide ce qui est en cours : annuler d'abord ce que les ordres n'ont pas validé.
            for ordre in ("rollback", "terminate"):
                subprocess.run(["db2", ordre], env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    return fin.returncode, fin.stdout.decode("cp1252", "replace")


def verifier_nom(base: str) -> None:
    if not NOM_BASE.fullmatch(base):
        raise ErreurBase(f"nom de base refusé : {base}")


def executer(base: str, ordres: str, *options: str, depuis: Path | None = None) -> str:
    """Ordres dans la base nommée, sans validation automatique. Une erreur annule tout."""
    verifier_nom(base)
    code, sortie = db2(f"CONNECT TO {base};\n{ordres}\n", "+c", "-s", *options, depuis=depuis)
    if code >= ERREUR:
        raise ErreurBase(f"{base} : ordre refusé, rien n'est validé\n{sortie}")
    return sortie


def lignes(base: str, requete: str) -> list[str]:
    """Résultat d'une requête d'une seule colonne de texte, sans doublon ni titre."""
    sortie = executer(base, f"SELECT '#' CONCAT COALESCE(X, '') FROM ({requete}) AS T (X) ORDER BY 1;")
    return [ligne.rstrip()[1:] for ligne in sortie.splitlines() if ligne.startswith("#")]


def scripts(dossier: Path = RACINE / "sql") -> list[tuple[int, Path]]:
    """Scripts dans l'ordre des numéros, à partir de 1, sans trou. La numérotation est commune aux périmètres."""
    trouves = []
    for chemin in dossier.glob("*.sql"):
        nom = NOM_SCRIPT.fullmatch(chemin.name)
        if not nom or len(chemin.name) > 40:
            raise ErreurBase(f"nom de script refusé : {chemin.name}")
        trouves.append((int(nom[1]), chemin))
    trouves.sort()
    if [numero for numero, _ in trouves] != list(range(1, len(trouves) + 1)):
        raise ErreurBase("numéros de scripts en double ou manquants")
    return trouves


def deja_appliques(base: str) -> list[str]:
    """Noms des scripts appliqués, dans l'ordre des numéros."""
    if not lignes(base, "SELECT TABNAME FROM SYSCAT.TABLES WHERE TABSCHEMA = 'SOC' AND TABNAME = 'TBSOCVER'"):
        return []
    # DIGITS donne dix chiffres : l'ordre du texte est alors celui des numéros.
    appliques = lignes(base, "SELECT DIGITS(VER_NUMERO) CONCAT RTRIM(VER_SCRIPT) FROM SOC.TBSOCVER")
    return [ligne[10:] for ligne in appliques]


def installer(base: str, dossier: Path = RACINE / "sql") -> list[str]:
    """Applique les scripts manquants et rend leurs noms."""
    connus, presents = deja_appliques(base), scripts(dossier)
    if connus != [chemin.name for _, chemin in presents[:len(connus)]]:
        raise ErreurBase(f"{base} : les scripts déjà appliqués ne sont pas ceux du dépôt : {connus}")
    faits = []
    for numero, chemin in presents[len(connus):]:
        executer(base, f"{chemin.read_text(encoding='ascii')}\n"
                       f"INSERT INTO SOC.TBSOCVER (VER_NUMERO, VER_SCRIPT, VER_HEURE)\n"
                       f"  VALUES ({numero}, '{chemin.name}', CURRENT TIMESTAMP);\nCOMMIT;")
        faits.append(chemin.name)
    return faits


def creer(base: str) -> None:
    """Base en ISO 8859-15 (C-09), attente d'un verrou limitée à 30 secondes (C-10).

    RESTRICTIVE : aucun droit n'est donné à PUBLIC. CREATE DATABASE refuse une base qui existe.
    """
    verifier_nom(base)
    code, sortie = db2(f"CREATE DATABASE {base} AUTOMATIC STORAGE YES USING CODESET ISO8859-15 TERRITORY FR"
                       f" RESTRICTIVE;\nUPDATE DB CFG FOR {base} USING LOCKTIMEOUT 30;\n", "-s")
    if code >= ERREUR:
        raise ErreurBase(f"{base} : création refusée\n{sortie}")
    # Sans droit pour PUBLIC, SOCEXE doit recevoir la charge de travail par défaut pour se connecter.
    # Db2 veut cet ordre seul dans sa transaction : il ne peut pas être dans un script de sql/.
    executer(base, "GRANT USAGE ON WORKLOAD SYSDEFAULTUSERWORKLOAD TO USER SOCEXE;\nCOMMIT;")


def main(arguments: list[str]) -> int:
    if len(arguments) != 2 or arguments[0] not in ("creer", "installer"):
        print(__doc__)
        return 2
    try:
        if arguments[0] == "creer":
            creer(arguments[1])
            print(f"{arguments[1]} : créée")
        else:
            print(f"{arguments[1]} : scripts appliqués : {', '.join(installer(arguments[1])) or 'aucun'}")
    except ErreurBase as erreur:
        print("ERREUR :", erreur)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
