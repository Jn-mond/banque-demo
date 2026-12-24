"""La chaîne du socle sur une base jetable : programmes, fichiers attendus, passages d'autres périmètres.

Les fichiers attendus sont calculés ici, sans aide des programmes.
"""

import os
import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

import pytest

import acces
import base as outil
import journee
from pilote_programmes import ETAT, Banque, Lancement, construire_avec_pannes, ecrit, fin, ouvre


def fichier(contrat: str, numero: int, jour: str, *corps: str) -> bytes:
    """Un fichier du socle, en enregistrements de 80 caractères."""
    lignes = [f"0{contrat:10}01.00SOC{jour}{numero:09}", *corps, fin(len(corps))]
    return "".join(f"{ligne:80}" for ligne in lignes).encode("ascii")


def fichier_journee(numero: int, ouverte: str, avant: str, apres: str) -> bytes:
    return fichier("JOURNEE", numero, ouverte, f"1{ouverte}{avant}{apres}")


def calendrier(numero: int, jour: str, premier: date, nombre: int, fermes: tuple[str, ...] = ()) -> bytes:
    tous = [premier + timedelta(n) for n in range(nombre)]
    return fichier("CALENDRIER", numero, jour, *(f"1{ecrit(j)}{'N' if ecrit(j) in fermes else ouvre(j)}" for j in tous))


class Chaine(Banque):
    """Les trois programmes du socle, sur une même base et dans un même dossier de sortie."""

    def __init__(self, dossier: Path, base: str):
        super().__init__(dossier, base)
        self.sortie = dossier / "sortie"
        self.sortie.mkdir()
        self.connexion = dossier / "SOCCNX"
        compte, mot = os.environ.get("SOC_COMPTE", ""), os.environ.get("SOC_MOT", "")
        self.connexion.write_bytes(f"{base:8}{compte:8}{mot:64}".encode())

    def programme(self, nom: str, panne: str) -> Path:
        dossier = self.dossier / "pannes" / nom if panne else self.dossier
        return dossier / (f"{nom}.exe" if acces.WINDOWS else nom)

    def fermeture(self, jour: str, panne: str = "", **fichiers) -> Lancement:
        fichiers = {"SOCPRM": f"{jour:80}".encode(), **fichiers}
        return Lancement(self.programme("PGSOCFER", panne), self.base, self.dossier, panne, **fichiers)

    def emission(self, panne: str = "", **fichiers) -> Lancement:
        fichiers = {"SOCJOU": self.dossier / "essai.jou", "SOCCAL": self.dossier / "essai.cal", **fichiers}
        return Lancement(self.programme("PGSOCEMI", panne), self.base, self.dossier, panne, **fichiers)

    def attente_pendant_une_emission(self, jour: str) -> float:
        """Secondes que met une fermeture refusée, lancée pendant que PGSOCEMI est en pause."""
        emission = self.emission("P00006")
        time.sleep(1.5)
        debut = time.monotonic()
        assert self.fermeture(jour).compte().code == 12
        duree = time.monotonic() - debut
        assert emission.compte().code == 0
        return duree

    def emettre(self) -> journee.Resultat:
        return journee.emettre(self.dossier, self.connexion, self.sortie)

    def fermer(self, jour: str) -> journee.Resultat:
        return journee.fermer(self.dossier, self.connexion, self.sortie, jour)

    def fichiers(self) -> dict[str, bytes]:
        return {chemin.name: chemin.read_bytes() for chemin in self.sortie.iterdir()}

    def passage(self, code: int | None, trait: str = "PGVIRIMP") -> None:
        """Un passage d'un autre périmètre, à la date ouverte. Sans code : il n'a pas fini."""
        ordres = (
            "INSERT INTO TBSOCPAS (PAS_NUMERO, PAS_TRAIT, PAS_VERSION, PAS_DATE, PAS_HEURE)"
            f" SELECT NEXT VALUE FOR SQSOCPAS, '{trait}', '1', COU_DATE, CURRENT TIMESTAMP FROM TBSOCCOU"
        )
        if code is not None:
            ordres += (
                ";\nINSERT INTO TBSOCFIN (FIN_NUMERO, FIN_HEURE, FIN_CODE, FIN_LUS, FIN_ECRITS)"
                f" SELECT MAX(PAS_NUMERO), CURRENT TIMESTAMP, {code}, 0, 0 FROM TBSOCPAS WHERE PAS_TRAIT = '{trait}'"
            )
        self.sql(ordres)

    def sql(self, ordres: str) -> None:
        outil.executer(self.base, f"SET CURRENT SCHEMA = 'SOC';\n{ordres};\nCOMMIT;")

    def etat(self) -> list[str]:
        return chaine_etat(self.base)


def chaine_etat(base: str) -> list[str]:
    return [ligne.rstrip() for ligne in outil.lignes(base, ETAT)]


@contextmanager
def banque_jetable(base: str, dossier: Path, pannes: tuple[str, ...] = ()) -> Iterator[Chaine]:
    """Base neuve et programmes compilés ; ceux de `pannes` ont aussi leur version à pannes. Tout est supprimé."""
    if os.environ.get("SOC_DB2") != "1":
        pytest.skip("Db2 non demandé (SOC_DB2=1)")
    outil.creer(base)
    try:
        # Un verrou attendu 8 secondes au lieu de 30 : le cas est essayé sans ralentir les tests.
        outil.db2(f"UPDATE DB CFG FOR {base} USING LOCKTIMEOUT 8;\nACTIVATE DATABASE {base};\n")
        outil.installer(base)
        chaine = Chaine(dossier, base)
        modules = [dossier / f"{module}.cbl" for module in acces.precompiler(base, dossier)]
        (dossier / "pannes").mkdir()
        for nom in ("PGSOCACT", "PGSOCFER", "PGSOCEMI"):
            source = acces.RACINE / f"src/batch/{nom}.cbl"
            acces.compiler(source, modules, dossier)
            if nom in pannes:
                construire_avec_pannes(source, modules, dossier / "pannes" / nom)
        chaine.executable = chaine.programme("PGSOCACT", "")
        chaine.a_pannes = chaine.programme("PGSOCACT", "oui")
        yield chaine
    finally:
        code, sortie = outil.db2(f"DEACTIVATE DATABASE {base};\nDROP DATABASE {base};\n", "-s")
        assert code == 0, sortie
