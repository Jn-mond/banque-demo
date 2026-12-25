"""Matrice de traçabilité règles <-> tests. Repris de VirementSepa.

Écrit docs/tracabilite.md et échoue (code 1) si une règle « livree » ou
« en_cours » n'a aucun test, si un test cite une règle inconnue, ou si un
scénario ou un cas COBOL ne cite aucune règle. Les tests Python sans règle
sont refusés par tests/python/conftest.py.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

from behave.parser import parse_feature

from perimetres import CODES

RACINE = Path(__file__).resolve().parents[1]
REGLE = rf"(?:{CODES})-RG-\d{{2}}"
MOTIF = re.compile(REGLE)
FAMILLES = ("COBOL", "Python", "Gherkin")


def lire_regles() -> dict[str, dict[str, str]]:
    with open(RACINE / "specs/regles.csv", encoding="utf-8", newline="") as f:
        return {ligne["regle"]: ligne for ligne in csv.DictReader(f, delimiter=";")}


def cas_cobol(source: str) -> list[str]:
    """Libellés des cas d'un programme de test : les constantes PIC X(40)."""
    code = "\n".join(ligne for ligne in source.splitlines() if ligne[6:7] != "*")
    return re.findall(r"PIC X\(40\)\s+VALUE\s+'([^']*)'", code)


def cas_cobol_sans_regle(source: str) -> list[str]:
    cas = cas_cobol(source)
    return [libelle for libelle in cas if not MOTIF.match(libelle)] if cas else ["aucun cas trouvé"]


def regles_python(source: str) -> set[str]:
    """Règles des étiquettes @pytest.mark.regle, et des cas Cas("nom", "règle", ...) de test_base.py."""
    marques = re.findall(r"^@pytest\.mark\.regle\(([^)]*)\)", source, re.M)
    cas = re.findall(rf"^ +(?:\*\()?Cas\(f?\"[^\"]*\", \"({REGLE})\"", source, re.M)
    return {regle for texte in marques + cas for regle in MOTIF.findall(texte)}


def regles_gherkin(texte: str) -> set[str]:
    return set(re.findall(rf"@({REGLE})", texte))


def scenarios_sans_regle(texte: str) -> list[str]:
    """Scénarios sans étiquette de règle, héritage compris."""
    noms = [s.name.split(" -- @")[0] for s in parse_feature(texte).walk_scenarios(with_outlines=True)
            if not any(MOTIF.fullmatch(etiquette) for etiquette in s.effective_tags)]
    return list(dict.fromkeys(noms))


def collecter() -> dict[str, dict[str, set[str]]]:
    couverture: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for chemin in sorted((RACINE / "tests/cobol").glob("UT*.cbl")):
        for libelle in cas_cobol(chemin.read_text(encoding="utf-8")):
            for regle in MOTIF.findall(libelle):
                couverture[regle]["COBOL"].add(chemin.name)
    for chemin in sorted((RACINE / "tests/python").glob("test_*.py")):
        for regle in regles_python(chemin.read_text(encoding="utf-8")):
            couverture[regle]["Python"].add(chemin.name)
    for chemin in sorted((RACINE / "specs").glob("*.feature")):
        for regle in regles_gherkin(chemin.read_text(encoding="utf-8")):
            couverture[regle]["Gherkin"].add(chemin.name)
    return couverture


def main() -> int:
    regles, couverture, erreurs = lire_regles(), collecter(), []
    lignes = ["# Matrice de traçabilité règles ↔ tests", "", "Générée par `tools/tracabilite.py`.", "",
              "| Règle | Libellé | Statut | " + " | ".join(FAMILLES) + " |",
              "| --- | --- | --- |" + " --- |" * len(FAMILLES)]
    for numero, regle in regles.items():
        tests = couverture.get(numero, {})
        cellules = [", ".join(sorted(tests.get(famille, []))) or "—" for famille in FAMILLES]
        lignes.append(f"| {numero} | {regle['libelle']} | {regle['statut']} | " + " | ".join(cellules) + " |")
        if regle["statut"] in ("livree", "en_cours") and not tests:
            erreurs.append(f"{numero} ({regle['statut']}) n'a aucun test")
    erreurs += [f"{numero} est cité par un test mais absent de specs/regles.csv"
                for numero in sorted(set(couverture) - set(regles))]
    for motif, sans_regle in (("specs/*.feature", scenarios_sans_regle), ("tests/cobol/UT*.cbl", cas_cobol_sans_regle)):
        for chemin in sorted(RACINE.glob(motif)):
            erreurs += [f"{chemin.name}, « {nom} » : aucune règle citée"
                        for nom in sans_regle(chemin.read_text(encoding="utf-8"))]
    (RACINE / "docs/tracabilite.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"Règles : {len(regles)}, dont {sum(bool(couverture.get(r)) for r in regles)} avec au moins un test.")
    for erreur in erreurs:
        print("ERREUR :", erreur)
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
