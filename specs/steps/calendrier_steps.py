from functools import cache

from behave import then, when

from pilote import aaaammjj, lancer


@cache
def reponses() -> dict[str, str]:
    """Réponse de SPSOCFET pour chaque jour de 2001 à 2100, dans l'ordre."""
    return {ligne[2:10]: ligne[14] for ligne in lancer("PGSOCPIL") if ligne[0] == "F"}

@when("on interroge le calendrier normal pour le {jour}")
def interroger(context, jour):
    context.reponse = reponses()[aaaammjj(jour)]


@then("le jour est ouvrable")
def verifier_ouvrable(context):
    assert context.reponse == "O", context.reponse


@when("on cherche le jour ouvrable qui suit le {jour}")
def chercher_suivant(context, jour):
    depart = aaaammjj(jour)
    context.suivant = next((j for j, reponse in reponses().items() if j > depart and reponse == "O"), None)


@then("on obtient le {jour}")
def verifier_suivant(context, jour):
    assert context.suivant == aaaammjj(jour), context.suivant
