"""Appel des règles du référentiel par le pilote PGREFAPP."""

from pilote import lancer

CENT = 100
TITULAIRES, RUBRIQUES = 10, 300  # tailles des tables de CPREFOUV et de CPREFRUB
# Zones d'entrée, dans l'ordre des copies CPREFxxx.
ZONES = {
    "SIR": {"siren": CENT},
    "AGE": {"naissance": 8, "date": 8},
    "DEL": {"fonction": 1, "date": 8, "jours": 2},
    "JUS": {"genre": 1, "verification": 8, "type": CENT, "numero": CENT, "pays": CENT, "date": CENT},
    "CLE": {"nom": 70, "prenoms": 70, "naissance": 8, "commune": 70, "pays": 2},
    "TYP": {"genre": 1, "siren": 1, "type": CENT, "effectif": CENT, "affaires": CENT, "bilan": CENT},
    "IDE": {"fonction": 1, "comptable": 8, "nom": CENT, "prenoms": CENT, "naissance": CENT, "commune": CENT,
            "pays_naissance": CENT, "denomination": CENT, "forme": CENT, "siren": CENT, "numero": CENT, "rue": CENT,
            "postal": CENT, "ville": CENT, "pays": CENT, "texte": CENT, "maxi": 3},
    "IBA": {"banque": 5, "guichet": 5, "ordre": 11},
    "QUA": {"fonction": 1, "date": 8, "personne": 12},
    "OUV": {"fonction": 1, "date": 8, "forme": CENT, "convention": CENT, "maxi": 2, "nombre": 3,
            **{f"titulaire{n}": 29 for n in range(1, TITULAIRES + 1)},
            "personne": 12, "piece": CENT, "titre": CENT, "taux": CENT, "lien": 1, "autres": 3},
    "MAN": {"fonction": 1, "date": 8, "titulaires": 2, "accords": 2, "mandataire": 1, "autre": 1, "personne": 12,
            "lien": 1, "mandat": 1, "debut": CENT, "terme": CENT, "fin": 8},
    "ETA": {"fonction": 1, "date": 8, "etat": 1, "forme": 1, "titulaires": 2, "accords": 2, "autre": 1, "jours": 2,
            "lettre": CENT, "piece": CENT, "origine": 1, "limite": 8, "blocage": 1, "solde": 1, "attente": 1},
    "ACT": {"fonction": 1, "sens": 1, "type": 3, "agent": 6, "cle": 35, "reference": 21, "contenu": 1, "recherche": 1,
            "type_demande": 3, "demandeur": 6, "application": 1, "blocage": 1},
    "RUB": {"sens": 1, "type": 3, "nombre": 5, **{f"rubrique{n}": 111 for n in range(1, RUBRIQUES + 1)}},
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
            lignes.append(f"D{position + debut:05}{len(morceau):02}{morceau.hex().upper()}")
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


def personne(genre="P", naissance="19900714", connue="O", decedee="N", verifiee="O") -> str:
    """Dessin de RQUA-PERSONNE. Une société n'a pas de date de naissance."""
    return f"{connue}{genre}{decedee}{verifiee}{naissance if genre == 'P' else '':8}"


def titulaire(numero="P000000001", qualite: str | None = None, sorte="C", representants=0, beneficiaires=0) -> str:
    return f"{numero:10}{personne() if qualite is None else qualite:12}{sorte:1}{representants:03}{beneficiaires:03}"


def ouverture(*titulaires: str, nombre: int | None = None, **changements: str) -> list[str]:
    zones = {f"titulaire{n}": t for n, t in enumerate(titulaires, 1)}
    modele = {"fonction": "O", "date": COMPTABLE, "forme": "I", "convention": "20261221", "maxi": "04",
              "nombre": f"{len(titulaires) if nombre is None else nombre:03}"}
    return appel("OUV", **{**modele, **zones, **changements})


MANDAT = {"fonction": "D", "date": COMPTABLE, "titulaires": "02", "accords": "02", "mandataire": "N", "autre": "N",
          "personne": personne(), "lien": "N", "mandat": "N", "debut": "20261228"}
COMPTE = {"date": COMPTABLE, "etat": "O", "forme": "J", "titulaires": "02", "accords": "02", "autre": "N",
          "jours": "30", "lettre": COMPTABLE, "piece": "LR0001", "origine": "C", "limite": "20270122", "blocage": "N",
          "solde": "O", "attente": "N"}
LIGNE = {"fonction": "L", "sens": "D", "type": "OUV", "agent": "AGT001", "cle": "A1"}
VALIDATION = {"fonction": "V", "sens": "V", "type": "OUV", "agent": "AGT002", "cle": "V1",
              "reference": "REF202612230000000001", "recherche": "O", "type_demande": "OUV", "demandeur": "AGT001",
              "application": "N"}


def man(**changements: str) -> list[str]:
    return appel("MAN", **{**MANDAT, **changements})


def eta(fonction: str, **changements: str) -> list[str]:
    return appel("ETA", **{"fonction": fonction, **COMPTE, **changements})


def act(modele: dict[str, str], **changements: str) -> list[str]:
    return appel("ACT", **{**modele, **changements})


def rub(sorte: str, rubriques: list[tuple[str, str, str]], sens="D", nombre: str | None = None) -> list[str]:
    """Rubriques : nom, rang, valeur. Au-delà de la table, seul le nombre part."""
    zones = {f"rubrique{n}": f"{nom:8}{rang:3}{valeur}" for n, (nom, rang, valeur) in enumerate(rubriques, 1)
             if n <= RUBRIQUES}
    return appel("RUB", sens=sens, type=sorte, nombre=nombre or f"{len(rubriques):05}", **zones)
