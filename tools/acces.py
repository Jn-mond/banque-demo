"""Construit les modules d'accès (src/base) et le pilote qui les essaie.

    python tools/acces.py NOM_DE_BASE

Db2 précompile chaque module dans la base nommée, puis SOCEXE reçoit le droit
de l'exécuter. Le même source sert aux deux compilateurs : cible MFCOB pour
Visual COBOL (Windows), IBMCOB pour GnuCOBOL (Linux).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import base as outil
from perimetres import CODES

RACINE = outil.RACINE
WINDOWS = os.name == "nt"
PILOTE = RACINE / "tests/acces/PGSOCAPB.cbl"
# Une erreur dans un module n'en crée aucun ; les vues non engagées sont interdites (CS).
OPTIONS = "ISOLATION CS DATETIME ISO SQLERROR NOPACKAGE VALIDATE BIND"
NOM_MODULE = re.compile(rf"DA({CODES})[A-Z0-9]{{3}}")


def precompiler(base: str, dossier: Path, sources: Path = RACINE / "src/base") -> list[str]:
    """Produit un .cbl par module et l'enregistre dans la base, au schéma de son périmètre. Tout ou rien."""
    cible = "MFCOB" if WINDOWS else "IBMCOB"
    modules = sorted(chemin.stem for chemin in sources.glob("*.sqb"))
    if not modules:
        raise outil.ErreurBase(f"aucun module dans {sources}")
    ordres = []
    for module in modules:
        nom = NOM_MODULE.fullmatch(module)
        if not nom:
            raise outil.ErreurBase(f"nom de module refusé : {module}")
        schema = nom[1]
        shutil.copyfile(sources / f"{module}.sqb", dossier / f"{module}.sqb")
        ordres += [
            f"PREP {module}.sqb PACKAGE USING {module} TARGET {cible} {OPTIONS}"
            f" COLLECTION {schema} QUALIFIER {schema};",
            f"GRANT EXECUTE ON PACKAGE {schema}.{module} TO USER SOCEXE;",
        ]
    outil.executer(base, "\n".join([*ordres, "COMMIT;"]), depuis=dossier)
    return modules


def lancer(commande: list[str], dossier: Path) -> None:
    fin = subprocess.run(commande, cwd=dossier, capture_output=True, stdin=subprocess.DEVNULL, timeout=300)
    if fin.returncode != 0:
        raise outil.ErreurBase((fin.stdout + fin.stderr).decode("cp1252", "replace"))


def dossiers_windows() -> tuple[str, str]:
    """Visual COBOL et le client Db2."""
    return (
        os.environ.get("VISUAL_COBOL", r"C:\Program Files (x86)\Rocket Software\Visual COBOL"),
        os.environ.get("DB2PATH", r"C:\Program Files\IBM\SQLLIB"),
    )


def environnement() -> dict[str, str]:
    """Environnement d'exécution : jamais de base par défaut (C-11), caractères de la base (C-09)."""
    env = {**os.environ, "DB2DBDFT": "AUCUNE", "DB2CODEPAGE": "923"}
    if WINDOWS:
        vc, db2 = dossiers_windows()
        env |= {
            "PATH": rf"{vc}\bin64;{db2}\bin;{env['PATH']}",
            "COBDIR": vc,
            "DB2INSTANCE": env.get("DB2INSTANCE", "DB2"),
        }
    return env


def compiler(programme: Path, modules: list[Path], dossier: Path) -> Path:
    """Compile et lie un programme principal avec les modules produits par Db2 et les sous-programmes."""
    sources = [programme, *sorted((RACINE / "src/cobol").glob("*.cbl")), *modules]
    if not WINDOWS:
        # DB2_HOME vient de db2profile. DB2PATH est propre à Windows : défini sous Linux, il bloque la commande db2.
        db2 = Path(os.environ["DB2_HOME"])
        # --no-as-needed : GnuCOBOL cherche les fonctions Db2 à l'exécution, l'éditeur de liens les croit inutiles.
        lancer(
            [
                "cobc",
                "-x",
                "-std=ibm-strict",
                "-debug",
                "-I",
                str(RACINE / "src/copy"),
                "-I",
                str(db2 / "include/cobol_a"),
                "-o",
                str(dossier / programme.stem),
                "-L",
                str(db2 / "lib64"),
                "-Q",
                "-Wl,--no-as-needed",
                *map(str, sources),
                "-ldb2",
            ],
            dossier,
        )
        return dossier / programme.stem
    vc, db2 = dossiers_windows()
    lignes = [
        "@echo off",
        f'call "{vc}\\CreateEnv.bat" >nul 2>&1',
        f'cd /d "{dossier}"',
        f"set PATH={vc}\\bin64;%PATH%",
        f"set LIB={vc}\\lib64;%LIB%",
        f"set COBCPY={RACINE}\\src\\copy;{db2}\\include\\cobol_mf",
    ]
    for source in sources:
        # Le code produit par Db2 refuse le dialecte Enterprise COBOL ; il vaut pour le nôtre seul (D-13).
        options = "" if source in modules else "DIALECT(ENTCOBOL) CHARSET(ASCII) NOOUTDD INDD(SYSIN 300 L)"
        lignes.append(f'cobol "{source}",{source.stem}.obj,nul,nul {options} CHECKNUM NOQUERY; || exit /b 1')
    objets = " ".join(f"{source.stem}.obj" for source in sources)
    executable = f"{programme.stem}.exe"
    lignes += [f'cbllink -o{executable} {objets} "{db2}\\lib\\db2api.lib"', f"if not exist {executable} exit /b 1"]
    (dossier / "construire.bat").write_text("\n".join(lignes) + "\nexit /b 0\n", encoding="cp1252")
    lancer(["cmd", "/c", str(dossier / "construire.bat")], dossier)
    return dossier / executable


def construire(base: str, dossier: Path, programme: Path = PILOTE) -> Path:
    outil.verifier_nom(base)
    dossier.mkdir(parents=True, exist_ok=True)
    return compiler(programme, [dossier / f"{module}.cbl" for module in precompiler(base, dossier)], dossier)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        print(construire(sys.argv[1], RACINE / "build/acces"))
    except outil.ErreurBase as erreur:
        sys.exit(f"ERREUR : {erreur}")
