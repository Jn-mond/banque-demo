"""Appel des règles du référentiel par le pilote PGREFAPP."""

from pilote import lancer

CENT = 100
# Zones d'entrée, dans l'ordre des copies CPREFxxx.
ZONES = {
    "SIR": {"siren": CENT},
    "AGE": {"naissance": 8, "date": 8},
    "DEL": {"fonction": 1, "date": 8},
    "JUS": {"genre": 1, "verification": 8, "type": CENT, "numero": CENT, "pays": CENT, "date": CENT},
    "CLE": {"nom": 70, "prenoms": 70, "naissance": 8, "commune": 70, "pays": 2},
    "TYP": {"genre": 1, "siren": 1, "type": CENT, "effectif": CENT, "affaires": CENT, "bilan": CENT},
    "IDE": {"fonction": 1, "comptable": 8, "nom": CENT, "prenoms": CENT, "naissance": CENT, "commune": CENT,
            "pays_naissance": CENT, "denomination": CENT, "forme": CENT, "siren": CENT, "numero": CENT, "rue": CENT,
            "postal": CENT, "ville": CENT, "pays": CENT, "texte": CENT, "maxi": 3},
}


def appel(module: str, **valeurs: str | bytes) -> list[str]:
    """Lignes du pilote pour un appel. Un texte part en ISO 8859-15 ; des octets partent tels quels."""
    lignes, position, restantes = [], 1, dict(valeurs)
    for zone, longueur in ZONES[module].items():
        valeur = restantes.pop(zone, "")
        octets = valeur if isinstance(valeur, bytes) else valeur.encode("iso8859-15")
        assert len(octets) <= longueur, (zone, len(octets))
        for debut in range(0, len(octets), 90):
            morceau = octets[debut:debut + 90]
            lignes.append(f"D{position + debut:04}{len(morceau):02}{morceau.hex().upper()}")
        position += longueur
    assert not restantes, restantes
    return [*lignes, f"A{module}"]


def reponses(appels: list[list[str]]) -> list[str]:
    """Une réponse par appel, sinon le pilote a dérivé."""
    lues = lancer("PGREFAPP", "\n".join([*(ligne for lignes in appels for ligne in lignes), "FIN"]) + "\n")
    assert len(lues) == len(appels), (len(lues), len(appels), lues[-1:])
    return lues


def reponse(module: str, **valeurs: str | bytes) -> str:
    return reponses([appel(module, **valeurs)])[0]


COMPTABLE = "20261223"
PERSONNE = {"fonction": "P", "comptable": COMPTABLE, "nom": "LEFÈVRE", "prenoms": "Anne-Marie", "naissance": "19900714",
            "commune": "Lyon", "pays_naissance": "FR"}
SOCIETE = {"fonction": "S", "denomination": "Société Générale d'Œuvres du Rhône", "forme": "SARL", "siren": "999999907"}
ADRESSE = {"fonction": "A", "numero": "12 bis", "rue": "rue de l'Église", "postal": "69003", "ville": "Lyon",
           "pays": "FR"}
PASSEPORT = {"genre": "P", "verification": COMPTABLE, "type": "PAS", "numero": "26AA00001", "pays": "FR",
             "date": "20310510"}
EXTRAIT = {"genre": "S", "verification": COMPTABLE, "type": "EXT", "numero": "2026B00001", "pays": "FR",
           "date": "20261201"}


def ide(modele: dict[str, str], **changements: str | bytes) -> list[str]:
    return appel("IDE", **{**modele, **changements})


def jus(modele: dict[str, str], **changements: str | bytes) -> list[str]:
    return appel("JUS", **{**modele, **changements})
