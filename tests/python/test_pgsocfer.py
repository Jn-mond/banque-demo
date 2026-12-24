"""PGSOCFER et PGSOCEMI : la journée ferme, la suivante s'ouvre, les fichiers paraissent (SOC_DB2=1).

La banque est installée par PGSOCACT, sur une base neuve. Les tests se suivent, du 23/12/2026 au
dernier jour du calendrier. Les fichiers attendus sont calculés ici, sans aide des programmes.
"""

import os
import shutil
import subprocess
import time
from datetime import date, timedelta
from pathlib import Path

import pytest

import acces
import base as outil
import journee
from pilote_programmes import (
    DERNIERE_FIN,
    ETAT,
    Banque,
    Lancement,
    construire_avec_pannes,
    detail,
    echouer_partout,
    ecrit,
    fin,
    jours,
    ouvre,
)

BASE = "SOCJOURN"
PREMIER = date(2026, 12, 21)
# La journée du 24/12/2026 a tout juste 400 jours devant elle ; les suivantes en ont moins.
NB_JOURS = 3 + 400 + 1

# Un passage annulé n'a rien écrit.
ECRITS_APRES_ECHEC = "SELECT CHAR(FIN_NUMERO) FROM SOC.TBSOCFIN WHERE FIN_CODE = 12 AND FIN_ECRITS <> 0"


def fichier(contrat: str, numero: int, jour: str, *corps: str) -> bytes:
    """Un fichier du socle, en enregistrements de 80 caractères."""
    lignes = [f"0{contrat:10}01.00SOC{jour}{numero:09}", *corps, fin(len(corps))]
    return "".join(f"{ligne:80}" for ligne in lignes).encode("ascii")


def fichier_journee(numero: int, ouverte: str, avant: str, apres: str) -> bytes:
    return fichier("JOURNEE", numero, ouverte, f"1{ouverte}{avant}{apres}")


def fichier_calendrier(numero: int, jour: str, fermes: tuple[str, ...] = ()) -> bytes:
    tous = [PREMIER + timedelta(n) for n in range(NB_JOURS)]
    return fichier("CALENDRIER", numero, jour, *(f"1{ecrit(j)}{'N' if ecrit(j) in fermes else ouvre(j)}" for j in tous))


class Chaine(Banque):
    """Les trois programmes du socle, sur une même base et dans un même dossier de sortie."""

    def __init__(self, dossier: Path):
        super().__init__(dossier, BASE)
        self.sortie = dossier / "sortie"
        self.sortie.mkdir()
        self.connexion = dossier / "SOCCNX"
        compte, mot = os.environ.get("SOC_COMPTE", ""), os.environ.get("SOC_MOT", "")
        self.connexion.write_bytes(f"{BASE:8}{compte:8}{mot:64}".encode())

    def programme(self, nom: str, panne: str) -> Path:
        dossier = self.dossier / "pannes" / nom if panne else self.dossier
        return dossier / (f"{nom}.exe" if acces.WINDOWS else nom)

    def fermeture(self, jour: str, panne: str = "", **fichiers) -> Lancement:
        fichiers = {"SOCPRM": f"{jour:80}".encode(), **fichiers}
        return Lancement(self.programme("PGSOCFER", panne), BASE, self.dossier, panne, **fichiers)

    def emission(self, panne: str = "", **fichiers) -> Lancement:
        fichiers = {"SOCJOU": self.dossier / "essai.jou", "SOCCAL": self.dossier / "essai.cal", **fichiers}
        return Lancement(self.programme("PGSOCEMI", panne), BASE, self.dossier, panne, **fichiers)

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
        sql(ordres)


def sql(ordres: str) -> None:
    outil.executer(BASE, f"SET CURRENT SCHEMA = 'SOC';\n{ordres};\nCOMMIT;")


def etat() -> list[str]:
    return [ligne.rstrip() for ligne in outil.lignes(BASE, ETAT)]


def journees() -> list[str]:
    return [ligne for ligne in etat() if ligne.startswith(("COU", "JOU", "ENV JOURNEE"))]


@pytest.fixture(scope="module")
def chaine(tmp_path_factory):
    if os.environ.get("SOC_DB2") != "1":
        pytest.skip("Db2 non demandé (SOC_DB2=1)")
    outil.creer(BASE)
    try:
        outil.db2(f"UPDATE DB CFG FOR {BASE} USING LOCKTIMEOUT 8;\nACTIVATE DATABASE {BASE};\n")
        outil.installer(BASE)
        dossier = tmp_path_factory.mktemp("journee")
        chaine = Chaine(dossier)
        modules = [dossier / f"{module}.cbl" for module in acces.precompiler(BASE, dossier)]
        (dossier / "pannes").mkdir()
        for nom in ("PGSOCACT", "PGSOCFER", "PGSOCEMI"):
            source = acces.RACINE / f"src/batch/{nom}.cbl"
            chaine.executable = acces.compiler(source, modules, dossier)
            if nom != "PGSOCACT":
                construire_avec_pannes(source, modules, dossier / "pannes" / nom)
        chaine.executable = chaine.programme("PGSOCACT", "")
        yield chaine
    finally:
        code, sortie = outil.db2(f"DEACTIVATE DATABASE {BASE};\nDROP DATABASE {BASE};\n", "-s")
        assert code == 0, sortie


# --- Installation


@pytest.mark.regle("SOC-RG-01", "SOC-RG-19")
def test_avant_la_premiere_ouverture(chaine):
    """Rien à fermer : refus. Rien à écrire : aucun fichier, et ce n'est pas une erreur."""
    refus = chaine.fermeture("20261223").compte()
    assert (refus.code, refus.motif) == (12, "94")
    assert outil.lignes(BASE, DERNIERE_FIN) == ["- 12 1 0"]
    (chaine.sortie / "JOURNEE.provisoire").write_bytes(b"reste d'un lancement interrompu")
    rendu = chaine.emettre()
    assert (rendu.code, chaine.fichiers(), etat()) == (0, {}, []), rendu
    assert chaine.attente_pendant_une_emission("20261223") > 1.5, "PGSOCEMI doit verrouiller la table"


@pytest.mark.regle("SOC-RG-17", "SOC-RG-07")
def test_ecrire_le_calendrier(chaine):
    """Chaque jour y est, avant même la première ouverture. L'écrire deux fois donne les mêmes octets."""
    chaine.appliquer("CAL", *jours(PREMIER, NB_JOURS))
    attendu = {"CALENDRIER": fichier_calendrier(1, "00010101")}
    for _ in range(2):
        rendu = chaine.emettre()
        assert (rendu.code, chaine.fichiers()) == (0, attendu), rendu
    assert sum(ligne.startswith("ECR CALENDRIER") for ligne in etat()) == 1


@pytest.mark.regle("SOC-RG-01", "SOC-RG-17")
def test_ouvrir_la_banque(chaine):
    chaine.appliquer("PAR", detail("20260101", "400", "CAL-JOURS-MINI"))
    chaine.appliquer("ATT", detail("20261223", objet="PGVIRIMP"), detail("20261223", objet="PGAUTRE"))
    chaine.appliquer("ATT", detail("20261224", objet="PGAUTRE", sens="X"))
    chaine.appliquer("OUV", detail("20261223"))
    assert journees() == ["COU 2026-12-23", "ENV JOURNEE   SOC1          2026-12-23"]


# --- Fermeture refusée


@pytest.mark.regle("SOC-RG-02", "SOC-RG-03")
def test_date_a_fermer_refusee(chaine):
    avant = etat()
    cas = [
        ("20261224", "95"),
        ("20261222", "95"),
        ("20261332", "93"),
        ("", "93"),
        ("2026-12-23", "66"),
        ("20261223X", "66"),
    ]
    for jour, motif in cas:
        compte = chaine.fermeture(jour).compte()
        assert (compte.code, compte.motif) == (12, motif), (jour, compte)
    for contenu in (None, b"", b"20261223", b"20261223" + b" " * 152, b"20261223" + b" " * 73):
        compte = chaine.fermeture("", SOCPRM=contenu).compte()
        assert (compte.code, compte.motif) == (12, "66"), (contenu, compte)
    assert etat() == avant


@pytest.mark.regle("SOC-RG-19")
def test_base_inaccessible(chaine):
    for nom, contenu in (
        ("absent", None),
        ("vide", b""),
        ("sans base", b" " * 80),
        ("fausse", f"{'SOCNEANT':80}".encode()),
    ):
        for lancement in (chaine.fermeture("20261223", SOCCNX=contenu), chaine.emission(SOCCNX=contenu)):
            assert lancement.compte().code == 12, nom
    assert not (chaine.dossier / "essai.jou").exists()


@pytest.mark.regle("SOC-RG-05")
def test_traitement_attendu_qui_manque(chaine):
    """Chaque traitement en cause est nommé, avec sa raison. Seul son dernier passage compte."""
    avant = etat()

    def en_cause() -> list[tuple[str, str]]:
        compte = chaine.fermeture("20261223").compte()
        assert (compte.code, compte.motif, etat()) == (12, "96", avant), compte
        return [
            tuple(mot.strip() for mot in ligne.split("MANQUE ")[1].split(", ")[:2])
            for ligne in compte.lignes
            if "MANQUE " in ligne
        ]

    assert en_cause() == [("PGAUTRE", "ABSENT"), ("PGVIRIMP", "ABSENT")]
    chaine.passage(0, "PGAUTRE")
    chaine.passage(None)
    assert en_cause() == [("PGVIRIMP", "SANS FIN")]
    chaine.passage(4)
    chaine.passage(12)
    assert en_cause() == [("PGVIRIMP", "CODE 12")]
    chaine.passage(4)


@pytest.mark.regle("SOC-RG-17")
def test_fermer_sans_avoir_ecrit_la_journee(chaine):
    avant = etat()
    compte = chaine.fermeture("20261223").compte()
    assert (compte.code, compte.motif, etat()) == (12, "97", avant)


# --- Écriture


@pytest.mark.regle("SOC-RG-17", "SOC-RG-19")
def test_sortie_impossible(chaine):
    """Un fichier qui ne peut pas être écrit : code 12, et l'envoi n'est pas noté écrit."""
    avant = etat()
    for nom in ("SOCJOU", "SOCCAL"):
        compte = chaine.emission(**{nom: chaine.dossier / "absent" / nom}).compte()
        assert (compte.code, compte.motif) == (12, "62"), compte
        assert outil.lignes(BASE, DERNIERE_FIN) == [f"2026-12-23 12 {NB_JOURS if nom == 'SOCJOU' else 0} 0"]
    assert etat() == avant


@pytest.mark.skipif(not Path("/dev/full").exists(), reason="disque toujours plein : propre à Linux")
@pytest.mark.regle("SOC-RG-04")
def test_disque_plein(chaine):
    avant = etat()
    for nom in ("SOCJOU", "SOCCAL"):
        compte = chaine.emission(**{nom: Path("/dev/full")}).compte()
        assert (compte.code, compte.motif) == (12, "62"), compte
    assert etat() == avant


@pytest.mark.regle("SOC-RG-04", "SOC-RG-19")
def test_ecriture_en_panne_a_chaque_appel(chaine):
    fini = echouer_partout(etat, chaine.emission)
    assert fini.code == 0 and "ECR JOURNEE   1" in etat()
    chaine.appels_emission = fini.appels
    # Lus : les jours, et la journée. Écrits : les mêmes, avec deux en-têtes et deux fins.
    assert outil.lignes(BASE, DERNIERE_FIN) == [f"2026-12-23 0 {NB_JOURS + 1} {NB_JOURS + 5}"]
    assert outil.lignes(BASE, ECRITS_APRES_ECHEC) == []
    assert (chaine.dossier / "essai.jou").read_bytes() == fichier_journee(1, "20261223", "20261222", "20261224")
    assert (chaine.dossier / "essai.cal").read_bytes() == fichier_calendrier(1, "00010101")


@pytest.mark.regle("SOC-RG-01", "SOC-RG-17")
def test_la_journee_ne_change_pas_pendant_l_ecriture(chaine):
    assert chaine.attente_pendant_une_emission("20261222") > 1.5, "PGSOCEMI doit retenir la journée"


@pytest.mark.regle("SOC-RG-04")
def test_nom_definitif(chaine):
    """Le fichier déjà paru ne change que si tout a réussi."""
    ancien = chaine.fichiers()
    faux = chaine.dossier / "faux"
    faux.write_bytes(f"{'SOCNEANT':80}".encode())
    assert journee.emettre(chaine.dossier, faux, chaine.sortie).code == 12
    assert chaine.fichiers() == ancien and "JOURNEE" not in ancien
    (chaine.sortie / "JOURNEE").mkdir()
    (chaine.sortie / "JOURNEE" / "occupe").touch()
    assert chaine.emettre().code == 12
    (chaine.sortie / "JOURNEE" / "occupe").unlink()
    (chaine.sortie / "JOURNEE").rmdir()
    assert chaine.emettre().code == 0
    assert chaine.fichiers() == {
        "JOURNEE": fichier_journee(1, "20261223", "20261222", "20261224"),
        "CALENDRIER": fichier_calendrier(1, "00010101"),
    }


# --- Fermeture


@pytest.mark.regle("SOC-RG-08")
def test_sans_duree_minimale(chaine):
    """Aucune valeur en vigueur pour CAL-JOURS-MINI : refus, au lieu de fermer sans contrôle."""
    appels = [ligne[12] for ligne in chaine.fermeture("20261222", "N00000").compte().lignes if "APPEL" in ligne]
    assert appels[-1] == "D"
    avant = etat()
    motifs = set()
    for numero in range(6, 14):
        compte = chaine.fermeture("20261223", f"V{numero:05}").compte()
        if compte.code != 12:
            break
        motifs.add(compte.motif)
        assert etat() == avant, (numero, compte)
        if compte.motif == "67":
            break
    assert "67" in motifs, motifs


@pytest.mark.regle("SOC-RG-04", "SOC-RG-02", "SOC-RG-19")
def test_fermeture_en_panne_a_chaque_appel(chaine):
    """La fermeture échoue partout sans rien changer, puis réussit. 400 jours devant : code 0."""
    fini = echouer_partout(etat, lambda panne: chaine.fermeture("20261223", panne))
    assert fini.code == 0
    chaine.appels = fini.appels
    assert journees() == [
        "COU 2026-12-24",
        "ENV JOURNEE   SOC1          2026-12-23",
        "ENV JOURNEE   SOC2          2026-12-24",
        "JOU 2026-12-23 2026-12-24",
    ]
    assert outil.lignes(BASE, DERNIERE_FIN) == ["2026-12-23 0 1 3"]
    assert outil.lignes(BASE, ECRITS_APRES_ECHEC) == []


@pytest.mark.regle("SOC-RG-04")
def test_fichiers_en_echec_apres_la_fermeture(chaine, monkeypatch):
    """PGSOCEMI a tout écrit, mais ne peut pas valider : code 12, et l'ancien fichier reste seul visible."""
    melange = chaine.dossier / "melange"
    melange.mkdir()
    for programme in (chaine.programme("PGSOCFER", ""), chaine.programme("PGSOCEMI", "oui")):
        shutil.copy2(programme, melange)
    ancien = {nom: contenu for nom, contenu in chaine.fichiers().items() if "." not in nom}
    monkeypatch.setenv("SOC_PANNE", f"E{chaine.appels_emission - 1:05}")
    rendu = journee.fermer(melange, chaine.connexion, chaine.sortie, "20261223")
    assert rendu.code == 12 and "DEJA FERMEE" in rendu.texte, rendu
    fichiers = chaine.fichiers()
    assert fichiers.pop("JOURNEE.provisoire") == fichier_journee(2, "20261224", "20261223", "20261228")
    del fichiers["CALENDRIER.provisoire"]
    assert fichiers == ancien


@pytest.mark.regle("SOC-RG-02", "SOC-RG-04")
def test_un_refus_n_ecrit_rien(chaine):
    rendu = chaine.fermer("20261228")
    assert rendu.code == 12 and "PGSOCEMI" not in rendu.texte, rendu


@pytest.mark.regle("SOC-RG-03", "SOC-RG-04")
def test_dix_relances(chaine):
    """Arrêt après la fermeture, avant le fichier : la relance l'écrit, sans avancer la date."""
    avant = journees()
    attendu = {
        "JOURNEE": fichier_journee(2, "20261224", "20261223", "20261228"),
        "CALENDRIER": fichier_calendrier(1, "00010101"),
    }
    for _ in range(10):
        rendu = chaine.fermer("20261223")
        assert (rendu.code, chaine.fichiers()) == (0, attendu), rendu
    assert journees() == avant


@pytest.mark.regle("SOC-RG-17", "SOC-RG-09")
def test_le_jour_suivant_change(chaine):
    """Le 28/12 ferme : JOURNEE annonce le 29/12, sous un nouveau numéro. Un autre jour ne le change pas."""
    chaine.appliquer("CAL", detail("20261230", "N"))
    assert sum(ligne.startswith("ENV JOURNEE") for ligne in journees()) == 2
    assert chaine.emettre().code == 0
    assert chaine.fichiers()["CALENDRIER"] == fichier_calendrier(2, "20261224", ("20261230",))
    demande = chaine.demander("CAL", detail("20261228", "N"))
    assert chaine.valider("CAL", demande.reference).code == 4
    # CALENDRIER est écrit, JOURNEE ne peut pas l'être : aucun des deux n'est noté écrit.
    avant = etat()
    assert chaine.emission(SOCJOU=chaine.dossier / "absent" / "SOCJOU").compte().motif == "62"
    assert etat() == avant
    assert chaine.emettre().code == 0
    assert chaine.fichiers() == {
        "JOURNEE": fichier_journee(3, "20261224", "20261223", "20261229"),
        "CALENDRIER": fichier_calendrier(3, "20261224", ("20261228", "20261230")),
    }


@pytest.mark.regle("SOC-RG-08", "SOC-RG-02")
def test_calendrier_trop_court(chaine):
    """Le week-end, les fériés et le jour fermé sont sautés. Moins de 400 jours : la journée ferme, code 4."""
    chaine.passage(0)
    refus = chaine.fermeture("20261224").compte()
    assert refus.motif == "96" and any("MANQUE PGAUTRE" in ligne for ligne in refus.lignes), "son dernier jour compte"
    chaine.passage(0, "PGAUTRE")
    rendu = chaine.fermer("20261224")
    assert rendu.code == 4 and "CALENDRIER COURT" in rendu.texte, rendu
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(4, "20261229", "20261224", "20261231")


@pytest.mark.regle("SOC-RG-03", "SOC-RG-04")
def test_reponse_perdue(chaine):
    """La base a fermé, mais la réponse est perdue : code 12. La relance rend 0, et n'avance pas."""
    chaine.passage(0)
    perdue = chaine.fermeture("20261229", f"A{chaine.appels - 1:05}").compte()
    assert perdue.code == 12 and "COU 2026-12-31" in etat(), perdue
    apres = journees()
    assert chaine.fermer("20261229").code == 0
    assert journees() == apres
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(5, "20261231", "20261229", "20270104")


@pytest.mark.regle("SOC-RG-04", "SOC-RG-19")
def test_fermeture_tuee(chaine):
    """Tuée juste avant la validation : rien n'a changé, et le passage reste sans fin."""
    chaine.passage(0)
    avant = etat()
    lancement = chaine.fermeture("20261231", f"P{chaine.appels - 1:05}")
    time.sleep(2.5)
    assert lancement.processus.poll() is None, "le programme devait être en pause"
    lancement.processus.kill()
    lancement.processus.communicate()
    assert etat() == avant


@pytest.mark.regle("SOC-RG-03", "SOC-RG-01")
def test_deux_fermetures_en_meme_temps(chaine):
    """La seconde attend, puis trouve la journée déjà fermée."""
    premiere = chaine.fermeture("20261231", "P00006")
    time.sleep(1.5)
    seconde = chaine.fermeture("20261231")
    comptes = [premiere.compte(), seconde.compte()]
    assert [c.code for c in comptes] == [4, 0], comptes
    # Le passage qui a attendu porte la nouvelle date : il compte pour la journée qui s'ouvre (C-12).
    assert outil.lignes(BASE, DERNIERE_FIN) == ["2027-01-04 0 1 0"]
    assert journees()[0] == "COU 2027-01-04"
    assert chaine.fermer("20261231").code == 0
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(6, "20270104", "20261231", "20270105")


@pytest.mark.regle("SOC-RG-05", "SOC-RG-19")
def test_un_traitement_encore_en_cours(chaine):
    chaine.passage(0)
    chaine.passage(None)
    compte = chaine.fermeture("20270104").compte()
    assert (compte.code, compte.motif) == (12, "96")
    chaine.passage(0)


@pytest.mark.regle("SOC-RG-02", "SOC-RG-17")
def test_dernier_jour_du_calendrier(chaine):
    """Le dernier jour s'ouvre, mais ne ferme pas. JOURNEE dit 00000000, puis le vrai jour dès qu'il est connu."""
    restants = [PREMIER + timedelta(n) for n in range((date(2027, 1, 6) - PREMIER).days, NB_JOURS)]
    chaine.appliquer("CAL", *(detail(ecrit(jour), "N") for jour in restants))
    assert chaine.fermer("20270104").code == 4
    assert chaine.fichiers()["JOURNEE"] == fichier_journee(7, "20270105", "20270104", "00000000")
    chaine.passage(0)
    avant = etat()
    refus = chaine.fermeture("20270105").compte()
    assert (refus.code, refus.motif, etat()) == (12, "98", avant)
    chaine.appliquer("CAL", detail("20270106", "O"))
    assert chaine.emettre().code == 0
    fermes = ("20261228", "20261230", *(ecrit(jour) for jour in restants[1:]))
    assert chaine.fichiers() == {
        "JOURNEE": fichier_journee(8, "20270105", "20270104", "20270106"),
        "CALENDRIER": fichier_calendrier(5, "20270105", fermes),
    }
    refus = chaine.fermeture("20270106").compte()
    assert (refus.code, refus.motif) == (12, "95")


@pytest.mark.technique("tools/journee.py : un appel faux n'a aucun effet, un programme absent est une erreur")
def test_lancement(tmp_path, capsys):
    assert [journee.main(a) for a in ([], ["fermer", "a", "b", "c"], ["emettre", "a", "b"], ["autre"])] == [12] * 4
    assert journee.main(["emettre", str(tmp_path), "b", str(tmp_path)]) == 12
    assert journee.main(["fermer", str(tmp_path), "b", str(tmp_path), "20261223"]) == 12
    assert journee.main(["emettre", str(tmp_path), "b", str(tmp_path / "absent")]) == 12
    assert "journee.py - " in capsys.readouterr().out


@pytest.mark.regle("SOC-RG-19")
@pytest.mark.parametrize("code", [-9, 1, 139, 3221225477])
def test_arret_brutal_d_un_programme(tmp_path, monkeypatch, code):
    """Un programme tué ou planté rend un code qui n'est pas le sien : c'est une erreur, jamais un succès."""
    monkeypatch.setattr(journee.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, code, b"", b""))
    assert journee.emettre(tmp_path, tmp_path, tmp_path).code == 12
    assert journee.fermer(tmp_path, tmp_path, tmp_path, "20261223").code == 12
