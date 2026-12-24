"""Contrôle une version avant de la livrer, et en donne les notes.

    python tools/livraison.py 0.1.0 > notes.md

Le numéro demandé doit être le plus récent de CHANGELOG.md et celui de tous
les programmes principaux : la trace d'un passage dit quelle version a tourné.
"""

import re
import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
NUMERO = re.compile(r"(0|[1-9]\d?)\.(0|[1-9]\d?)\.(0|[1-9]\d?)")
TITRE = re.compile(r"^## \[(\d[^\]]*)\](.*)$", re.M)
VERSION_COBOL = re.compile(r"^ {6} .*\bW-VERSION\s+PIC X\(11\) VALUE '([^']*)'\.", re.M)


def derniere_version(journal: str) -> str | None:
    titre = TITRE.search(journal)
    return titre[1] if titre else None


def notes(journal: str, version: str) -> str | None:
    """Texte de la section de cette version, ou None si elle manque."""
    section = re.search(rf"^## \[{re.escape(version)}\].*?$(.*?)(?=^## \[|\Z)", journal, re.M | re.S)
    return section[1].strip() if section else None


def defaut_de_date(journal: str, version: str) -> str | None:
    suite = next(titre[2] for titre in TITRE.finditer(journal) if titre[1] == version)
    try:
        if not re.fullmatch(r" - \d{4}-\d\d-\d\d", suite):
            raise ValueError
        date.fromisoformat(suite[3:])
    except ValueError:
        return f"CHANGELOG.md, [{version}] : date absente ou fausse, attendu « - AAAA-MM-JJ »"
    return None


def ecarts(racine: Path, version: str) -> list[str]:
    if not NUMERO.fullmatch(version):
        return [f"{version} : numéro de version attendu X.Y.Z, de 0 à 99 chacun, sans zéro devant"]
    journal = (racine / "CHANGELOG.md").read_text(encoding="utf-8")
    texte = notes(journal, version)
    if texte is None:
        return [f"CHANGELOG.md : pas de section [{version}]"]
    defauts = []
    if derniere_version(journal) != version:
        defauts.append(f"{version} n'est pas la plus récente du CHANGELOG : {derniere_version(journal)}")
    if defaut := defaut_de_date(journal, version):
        defauts.append(defaut)
    if not texte:
        defauts.append(f"CHANGELOG.md : section [{version}] vide")
    attendue = ".".join(f"{int(n):02d}" for n in version.split("."))
    programmes = sorted((racine / "src/batch").glob("PG*.cbl"))
    if not programmes:
        defauts.append("src/batch : aucun programme principal")
    for programme in programmes:
        trouvees = VERSION_COBOL.findall(programme.read_text(encoding="utf-8"))
        if trouvees != [attendue]:
            defauts.append(f"{programme.stem} : W-VERSION {trouvees or 'absente'}, attendu {attendue}")
    return defauts


def main(arguments: list[str]) -> int:
    if len(arguments) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    if defauts := ecarts(RACINE, arguments[0]):
        print(*defauts, sep="\n", file=sys.stderr)
        return 1
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(notes((RACINE / "CHANGELOG.md").read_text(encoding="utf-8"), arguments[0]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
