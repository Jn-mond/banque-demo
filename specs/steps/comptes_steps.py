from behave import given, then, when

from pilote import aaaammjj
from pilote_ref import COMPTABLE, LIGNE, VALIDATION, act, appel, eta, man, ouverture, personne, reponses, titulaire

VERIFIEES = [titulaire(f"P{n:09}") for n in range(1, 6)]
TITULAIRES = {"une personne vérifiée": VERIFIEES[:1], "deux personnes vérifiées": VERIFIEES[:2],
              "une personne vérifiée et une non vérifiée": [
                  VERIFIEES[0], titulaire("P000000002", personne(verifiee="N"))],
              "quatre personnes": VERIFIEES[:4], "cinq personnes": VERIFIEES,
              "deux fois la même personne": VERIFIEES[:1] * 2}
FORMES = {"individuel": "I", "joint": "J", "indivis": "N"}
ETATS = {"ouvert": "O", "en clôture": "E", "clos": "C"}
ACTIONS = {"clôturer": "C", "retirer la clôture": "R", "clore": "F", "modifier": "M"}


def demander(context, lignes):
    """Le motif, puis le reste de la réponse."""
    lue = reponses([lignes])[0]
    context.motif, context.suite = lue[:4], lue[5:]


@when("on ouvre un compte avec une convention du {jour}")
def ouvrir_avec_convention(context, jour):
    demander(context, ouverture(titulaire(), convention=aaaammjj(jour)))


@when("on ouvre un compte {forme:w} pour {titulaires}")
def ouvrir(context, forme, titulaires):
    if titulaires.startswith("une société"):
        nombres = [int(mot) for mot in titulaires.split() if mot.isdigit()]
        liste = [titulaire(qualite=personne("S"), sorte="E", representants=nombres[0], beneficiaires=nombres[1])]
    else:
        liste = TITULAIRES[titulaires]
    demander(context, ouverture(*liste, forme=FORMES[forme]))


@when("un associé à {taux} % est déclaré au titre du capital")
def declarer_associe(context, taux):
    demander(context, appel("OUV", fonction="B", date=COMPTABLE, personne=personne(), titre="C", taux=taux, lien="N",
                            autres="000"))


@when("on calcule l'IBAN du compte d'ordre {ordre:d}")
def calculer_iban(context, ordre):
    demander(context, appel("IBA", banque="99903", guichet="00001", ordre=f"{ordre:011}"))


@then("l'IBAN est {iban}")
def verifier_iban(context, iban):
    assert (context.motif, context.suite) == ("0000", f"{iban}."), context.suite


@when("{qui} dénonce un compte {forme}")
def denoncer(context, qui, forme):
    accords, autre = {"un titulaire": ("01", "N"), "un mandataire": ("00", "O")}[qui]
    demander(context, eta("D", forme=FORMES[forme], accords=accords, autre=autre))


@when("on demande de clore un compte {blocage}, {solde} et {attente}")
def clore(context, blocage, solde, attente):
    demander(context, eta("F", etat="E", blocage={"bloqué": "O", "sans blocage": "N"}[blocage],
                          solde={"à zéro": "O", "qui n'est pas à zéro": "N"}[solde],
                          attente={"avec une opération en attente": "O", "sans rien en attente": "N"}[attente]))


@then("les motifs sont {motifs}")
def verifier_motifs(context, motifs):
    attendus = [] if motifs == "aucun" else motifs.split()
    nombre, codes = context.suite[11:].split()
    lus = [codes[n:n + 4] for n in range(0, 4 * int(nombre), 4)]
    assert lus == attendus, context.suite


@when("on demande de {action} un compte {etat}")
def changer_etat(context, action, etat):
    demander(context, eta(ACTIONS[action], etat=ETATS[etat]))


@then('le compte est "{ensuite}"')
def verifier_compte(context, ensuite):
    if ensuite == "inchangé":
        attendu = "  "
    else:
        etat, forme = ensuite.split(", ")
        attendu = ETATS[etat] + FORMES[forme]
    assert context.suite[:2] == attendu, context.suite


@when("{accords:d} titulaires sur {nombre:d} demandent la clôture le {jour}")
def demander_cloture(context, accords, nombre, jour):
    demander(context, eta("C", titulaires=f"{nombre:02}", accords=f"{accords:02}", date=aaaammjj(jour)))


@then("le compte est à clore au plus tard le {jour}")
def verifier_limite(context, jour):
    assert context.suite[2:10] == aaaammjj(jour), context.suite


@given("une lettre de la banque du {jour}")
def envoyer_lettre(context, jour):
    """La limite vient de la demande de clôture, comme elle sera gardée dans la base."""
    demander(context, eta("B", date=aaaammjj(jour), lettre=aaaammjj(jour)))
    assert context.motif == "0000", context.motif
    context.limite = context.suite[2:10]


@when("on demande de clore le {jour}")
def clore_un_jour(context, jour):
    demander(context, eta("F", etat="E", origine="B", limite=context.limite, date=aaaammjj(jour)))


@when("{accords:d} titulaire sur {nombre:d} donne un mandat du {debut} au {terme}")
def donner_mandat(context, accords, nombre, debut, terme):
    demander(context, man(accords=f"{accords:02}", titulaires=f"{nombre:02}", debut=aaaammjj(debut),
                          terme=aaaammjj(terme)))


@given("un mandat du {debut} au {terme}")
def connaitre_mandat(context, debut, terme):
    context.mandat = {"debut": aaaammjj(debut), "terme": aaaammjj(terme)}


@given("il a pris fin le {jour}")
def finir_mandat(context, jour):
    context.mandat["fin"] = aaaammjj(jour)


@when("on demande s'il est actif le {jour}")
def lire_mandat(context, jour):
    demander(context, man(fonction="A", date=aaaammjj(jour), **context.mandat))


@then("la réponse est {reponse}")
def verifier_pouvoir(context, reponse):
    assert (context.motif, context.suite) == ("0000", {"oui": "O.", "non": "N."}[reponse]), context.suite


@when("un titulaire le révoque")
def revoquer(context):
    demander(context, man(fonction="R", accords="01", **context.mandat))


@when("{demandeur} dépose la demande {action} et {valideur} la valide")
def valider(context, demandeur, action, valideur):
    demander(context, act(VALIDATION, type=action, type_demande=action, demandeur=demandeur, agent=valideur))


@when("{agent} envoie une demande {sorte}")
def envoyer(context, agent, sorte):
    demander(context, act(LIGNE, agent=agent, type=sorte))


@then("elle s'applique {effet}")
def verifier_effet(context, effet):
    attendu = {"tout de suite": "I.", "après validation": "A."}[effet]
    assert (context.motif, context.suite) == ("0000", attendu), context.suite


@when("un compte est ouvert le {jour}")
def ouvrir_le(context, jour):
    demander(context, appel("DEL", fonction="D", date=aaaammjj(jour)))


@then("il est à déclarer au plus tard le {jour}")
def verifier_declaration(context, jour):
    assert (context.motif, context.suite) == ("0000", f"{aaaammjj(jour)}."), context.suite


@when("la même clé revient avec {contenu}")
def reprendre_cle(context, contenu):
    demander(context, act(LIGNE, fonction="C", contenu={"le même contenu": "O", "un autre contenu": "N"}[contenu]))
