from behave import given, then, when

from pilote import aaaammjj
from pilote_ref import COMPTABLE, EXTRAIT, PASSEPORT, PERSONNE, SOCIETE, appel, ide, jus, reponses

PIECES = {"un passeport": PASSEPORT, "une carte": {**PASSEPORT, "type": "CNI"}, "un extrait": EXTRAIT}


@when("on contrôle une personne née le {naissance} à {commune}, {pays}")
def controler_personne(context, naissance, commune, pays):
    jour = "".join(reversed(naissance.split("/")))  # aaaammjj() refuserait la date impossible avant le programme
    context.motif = reponses([ide(PERSONNE, naissance=jour, commune=commune, pays_naissance=pays)])[0]


@when("on contrôle une société de SIREN {siren}")
def controler_societe(context, siren):
    context.motif = reponses([ide(SOCIETE, siren=siren)])[0]


@when("on demande si une personne née le {naissance} est majeure le {jour}")
def demander_age(context, naissance, jour):
    context.motif = reponses([appel("AGE", naissance=aaaammjj(naissance), date=aaaammjj(jour))])[0]


@when("on vérifie {piece} du {jour}")
def verifier_piece(context, piece, jour):
    context.motif = reponses([jus(PIECES[piece], date=aaaammjj(jour))])[0]


def cle(nom: str, prenoms: str, naissance: str) -> str:
    jour = aaaammjj(naissance)
    lue = reponses([appel("CLE", nom=nom, prenoms=prenoms, naissance=jour, commune="Lyon", pays="FR")])[0]
    assert lue.startswith("0000 "), lue
    return lue


@given("{nom} {prenoms}, née le {naissance} à Lyon, est connue")
def connaitre(context, nom, prenoms, naissance):
    context.connue = cle(nom, prenoms, naissance)


@when("on compare {nom}, {prenoms}, née le {naissance} à Lyon")
def comparer(context, nom, prenoms, naissance):
    context.comparee = cle(nom, prenoms, naissance)


@then("c'est {verdict}")
def verifier_verdict(context, verdict):
    attendu = {"la même personne": True, "une autre personne": False}[verdict]
    assert (context.comparee == context.connue) == attendu


@when('une personne sans SIREN se déclare "{sorte}"')
def declarer_personne(context, sorte):
    context.motif = reponses([appel("TYP", genre="P", siren="N", type=sorte)])[0]


@when('une société de {effectif} personnes et {affaires} euros se déclare "{sorte}"')
def declarer_societe(context, effectif, affaires, sorte):
    context.motif = reponses([appel("TYP", genre="S", siren="O", type=sorte, effectif=effectif, affaires=affaires)])[0]


@when("on contrôle un nom de {longueur:d} caractères")
def controler_longueur(context, longueur):
    context.motif = reponses([ide(PERSONNE, nom="N" * longueur)])[0]


@when('on contrôle la dénomination "{nom}"')
def controler_nom(context, nom):
    """Ce qui n'existe pas en ISO 8859-15 arrive comme l'émetteur l'aurait écrit : en UTF-8."""
    try:
        octets = nom.encode("iso8859-15")
    except UnicodeEncodeError:
        octets = nom.encode("utf-8")
    context.motif = reponses([ide(SOCIETE, denomination=octets, comptable=COMPTABLE)])[0]


@then("le motif est {motif}")
def verifier_motif(context, motif):
    assert context.motif == motif, context.motif
