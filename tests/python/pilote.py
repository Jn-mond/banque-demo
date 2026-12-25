"""Appel des sous-programmes COBOL par les deux pilotes de test.

PILOTE_DOSSIER désigne un autre dossier de programmes : tools/visualcobol.ps1
s'en sert pour lancer les mêmes tests sur les programmes de Visual COBOL.
"""

import os
import subprocess
import tempfile
from datetime import datetime
from decimal import Decimal
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]


def lancer(programme: str, entree: str = "") -> list[str]:
    """Lignes affichées par un pilote. GnuCOBOL lit l'entrée standard ; Visual
    COBOL lit, comme z/OS, le fichier SYSIN désigné par dd_SYSIN."""
    dossier = Path(os.environ.get("PILOTE_DOSSIER", RACINE / "build"))
    executable = dossier / (programme + (".exe" if os.name == "nt" else ""))
    with tempfile.TemporaryDirectory() as temporaire:
        sysin = Path(temporaire, "SYSIN")
        sysin.write_text(entree, encoding="ascii")
        with open(sysin, encoding="ascii") as flux:
            resultat = subprocess.run([executable], stdin=flux, capture_output=True, check=True, timeout=60,
                                      encoding="iso8859-15",
                                      env={**os.environ, "COB_LIBRARY_PATH": str(dossier), "dd_SYSIN": str(sysin)})
    return resultat.stdout.splitlines()

def appeler(lignes: list[str]) -> list[str]:
    """Un appel par ligne ; une réponse par appel, sinon le pilote a dérivé."""
    reponses = lancer("PGSOCAPP", "\n".join([*lignes, "FIN"]) + "\n")
    assert len(reponses) == len(lignes), (len(reponses), len(lignes), reponses[-1:])
    return reponses


def aaaammjj(texte: str) -> str:
    """De 24/12/2026 à 20261224."""
    return datetime.strptime(texte, "%d/%m/%Y").strftime("%Y%m%d")


def signe(valeur: Decimal, entiers: int, decimales: int) -> str:
    """Zone signée, signe en tête et séparé."""
    chiffres = int(abs(valeur).scaleb(decimales))
    assert Decimal(chiffres).scaleb(-decimales) == abs(valeur) and chiffres < 10 ** (entiers + decimales)
    return ("-" if valeur < 0 else "+") + f"{chiffres:0{entiers + decimales}}"


def mnt(fonction="A", a=Decimal(0), b=Decimal(0), calcul=Decimal(0), devise="EUR") -> str:
    return f"MNT{fonction}{devise}{signe(a, 13, 2)}{signe(b, 13, 2)}{signe(calcul, 13, 10)}"


def montant_lu(reponse: str) -> tuple[str, Decimal]:
    rc, zone = reponse.split(" ")
    return rc, Decimal(zone).scaleb(-2)


def typ(genre: str, valeur: str, mini="", maxi="", presence="N") -> str:
    return f"TYP{genre}{presence}{mini:50}{maxi:50}{valeur:50}"


def ctr(fonction: str, ligne="", montant=Decimal(0), contrat="JOURNEE", majeure=1) -> str:
    return f"CTR{fonction}{contrat:10}{majeure:02}{signe(montant, 13, 2)}{ligne:120}"


def sen(fonction="D", ouverte: str | None = "20261223", etape="D", genre="CAL", agent="AGT001", cle="A1",
        demandeur="", sens="A", objet="", jour="", valeur="", ouvrable="") -> str:
    banque = f"O{ouverte}" if ouverte else "N00010101"
    return (f"SEN{fonction}{banque}{etape}{genre:3}{agent:6}{cle:35}{demandeur:6}{sens:1}{objet:16}{jour:8}"
            f"{valeur:50}{ouvrable:1}")


def clo(fonction="S", demandee="20261223", ouverte: str | None = "20261223", fermee=False, manquants=0, ecrit=True,
        suivante="20261224", fin="20291231", mini=400) -> str:
    banque = f"O{ouverte}" if ouverte else "N00010101"
    return (f"CLO{fonction}{demandee:8}{banque}{'O' if fermee else 'N'}{manquants:09}{'O' if ecrit else 'N'}"
            f"{suivante:8}{fin:8}{mini:09}")
