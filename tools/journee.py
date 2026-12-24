"""Lance la fermeture de la journée et l'écriture des fichiers du socle.

    python tools/journee.py fermer  PROGRAMMES CONNEXION SORTIE AAAAMMJJ
    python tools/journee.py emettre PROGRAMMES CONNEXION SORTIE

PROGRAMMES : dossier de PGSOCFER et PGSOCEMI. CONNEXION : fichier SOCCNX, à protéger comme un
mot de passe. SORTIE : dossier où paraissent les fichiers JOURNEE et CALENDRIER.

La date à fermer est toujours donnée : une relance garde la même, et ne ferme donc rien de plus
(SOC-RG-03). Un fichier est écrit sous un nom provisoire. Il ne prend son nom définitif que si
PGSOCEMI rend 0 ou 4 : un fichier incomplet n'est jamais visible.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

import acces

ACCEPTES = (0, 4)
ERREUR = 12
# JOURNEE en dernier : quand elle paraît, le calendrier est déjà là.
FICHIERS = (("CALENDRIER", "SOCCAL"), ("JOURNEE", "SOCJOU"))


class Resultat(NamedTuple):
    code: int
    texte: str


def lancer(programme: str, programmes: Path, **fichiers: Path) -> Resultat:
    """Un programme et ses fichiers, par nom DD. Un arrêt anormal est une erreur."""
    executable = programmes / (f"{programme}.exe" if acces.WINDOWS else programme)
    env = {**acces.environnement(), **{f"dd_{nom}": str(chemin) for nom, chemin in fichiers.items()}}
    try:
        fin = subprocess.run([str(executable)], env=env, capture_output=True, stdin=subprocess.DEVNULL)
    except OSError as erreur:
        return Resultat(ERREUR, f"journee.py - {programme} : {erreur}\n")
    code = fin.returncode if fin.returncode in (*ACCEPTES, 12, 16) else ERREUR
    return Resultat(code, (fin.stdout + fin.stderr).decode("iso8859-15").replace("\r", ""))


def vider_sur_disque(chemin: Path) -> None:
    """Sans cela, une coupure de courant pourrait laisser un fichier vide sous son nom définitif."""
    with chemin.open("rb+") as fichier:
        os.fsync(fichier.fileno())


def emettre(programmes: Path, connexion: Path, sortie: Path) -> Resultat:
    """Écrit les fichiers, puis leur donne leur nom définitif."""
    provisoires = {dd: sortie / f"{nom}.provisoire" for nom, dd in FICHIERS}
    try:
        for chemin in provisoires.values():
            chemin.unlink(missing_ok=True)
        rendu = lancer("PGSOCEMI", programmes, SOCCNX=connexion, **provisoires)
        if rendu.code in ACCEPTES:
            for nom, dd in FICHIERS:
                # Un contrat sans envoi ne produit pas de fichier.
                if provisoires[dd].exists():
                    vider_sur_disque(provisoires[dd])
                    os.replace(provisoires[dd], sortie / nom)
        return rendu
    except OSError as erreur:
        return Resultat(ERREUR, f"journee.py - {erreur}\n")


def fermer(programmes: Path, connexion: Path, sortie: Path, date: str) -> Resultat:
    """Ferme la journée nommée, puis écrit les fichiers. Un refus n'écrit rien."""
    with tempfile.TemporaryDirectory() as dossier:
        parametre = Path(dossier, "SOCPRM")
        parametre.write_bytes(f"{date:80}".encode("iso8859-15"))
        fermeture = lancer("PGSOCFER", programmes, SOCCNX=connexion, SOCPRM=parametre)
    if fermeture.code not in ACCEPTES:
        return fermeture
    emission = emettre(programmes, connexion, sortie)
    return Resultat(max(fermeture.code, emission.code), fermeture.texte + emission.texte)


def main(arguments: list[str]) -> int:
    actions = {"fermer": (fermer, 4), "emettre": (emettre, 3)}
    if not arguments or arguments[0] not in actions or len(arguments) - 1 != actions[arguments[0]][1]:
        print(__doc__)
        return ERREUR
    fonction, _ = actions[arguments[0]]
    rendu = fonction(*map(Path, arguments[1:4]), *arguments[4:])
    print(rendu.texte, end="")
    return rendu.code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
