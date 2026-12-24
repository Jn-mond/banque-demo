"""Appel des modules d'accès par le pilote PGSOCAPB. Les zones sont lues dans les copies COBOL."""

import os
import re
import subprocess
import tempfile
from pathlib import Path

import acces
import normes

COMPTE_RENDU = {"rc": 2, "code": 10, "etat": 5}


def zones(objet: str) -> dict[str, int]:
    """Zones d'une copie et leur longueur, dans l'ordre."""
    source = (normes.RACINE / f"src/copy/CPSOC{objet}.cpy").read_text(encoding="ascii")
    trouvees = [
        re.fullmatch(rf"05\s+S{objet}-([A-Z-]+)\s+PIC [X9]\((\d+)\)", phrase) for phrase in normes.phrases(source)
    ]
    return {z[1]: int(z[2]) for z in trouvees if z}


ZONES = {objet: zones(objet) for objet in ("CNX", "PAS", "JOU", "CAL", "PAR", "ATT", "ACT", "REF", "ENV")}


def appel(objet: str, fonction: str = "", **valeurs) -> str:
    """Une ligne pour le pilote. MOT_DE_PASSE désigne la zone MOT-DE-PASSE."""
    if objet == "PAU":
        return f"PAU{int(fonction):03}"
    champs = {nom.replace("_", "-"): valeur for nom, valeur in valeurs.items()}
    if fonction:
        champs["FONCTION"] = fonction
    ligne = objet
    for nom, longueur in ZONES[objet].items():
        valeur = champs.pop(nom, "")
        texte = f"{valeur:0{longueur}}" if isinstance(valeur, int) else f"{valeur:{longueur}}"
        assert len(texte) == longueur, (nom, valeur)
        ligne += texte
    assert not champs, champs
    return ligne


def lire(objet: str, ligne: str) -> dict[str, str]:
    if objet == "PAU":
        return {}
    rendu, position = {}, 0
    for nom, longueur in (COMPTE_RENDU | ZONES[objet]).items():
        rendu[nom] = ligne[position : position + longueur].rstrip()
        position += longueur
    rendu["code"] = int(rendu["code"])
    return rendu


class Session:
    """Une exécution du pilote : une connexion, des appels, puis une annulation."""

    def __init__(self, executable: Path, base: str, *appels: tuple, page: str = "923"):
        self.objets = ["CNX", *(a[0] for a in appels), "CNX", "CNX"]
        compte = {"COMPTE": os.environ.get("SOC_COMPTE", ""), "MOT_DE_PASSE": os.environ.get("SOC_MOT", "")}
        lignes = [
            appel("CNX", "C", BASE=base, **compte),
            *(appel(a[0], a[1], **(a[2] if len(a) > 2 else {})) for a in appels),
            appel("CNX", "A"),
            appel("CNX", "D"),
        ]
        self.dossier = tempfile.TemporaryDirectory()
        sysin = Path(self.dossier.name, "SYSIN")
        sysin.write_bytes(("\n".join([*lignes, "FIN"]) + "\n").encode("iso8859-15"))
        self.flux = open(sysin, "rb")
        self.processus = subprocess.Popen(
            [str(executable)],
            stdin=self.flux,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={**acces.environnement(), "dd_SYSIN": str(sysin), "DB2CODEPAGE": page},
        )

    def tout(self) -> list[dict[str, str]]:
        """Tous les comptes rendus, connexion comprise."""
        try:
            sortie, erreurs = self.processus.communicate(timeout=60)
        finally:
            self.processus.kill()
            self.flux.close()
            self.dossier.cleanup()
        lignes = sortie.decode("iso8859-15").replace("\r", "").split("\n")[:-1]
        assert len(lignes) == len(self.objets), (sortie[-600:], erreurs[-600:])
        return [lire(objet, ligne) for objet, ligne in zip(self.objets, lignes, strict=True)]

    def resultats(self) -> list[dict[str, str]]:
        rendus = self.tout()
        assert [rendus[i]["rc"] for i in (0, -2, -1)] == ["00"] * 3, (rendus[0], rendus[-2:])
        return rendus[1:-2]
