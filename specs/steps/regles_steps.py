from datetime import date, timedelta
from decimal import Decimal

from behave import then, when

from pilote import aaaammjj, appeler, clo, ctr, mnt, montant_lu, sen, signe, typ


def decimal(texte: str) -> Decimal:
    return Decimal(texte.replace(",", "."))


def lire_fichier(annonces: int | None, lus: int = 0, version: str = "01.00") -> str:
    lignes = [f"0JOURNEE   {version}SOC20261223000000001"] + ["1"] * lus
    if annonces is not None:
        lignes.append(f"9{annonces:09}{signe(Decimal(0), 15, 2)}")
    return appeler([ctr("C"), *(ctr("L", ligne) for ligne in lignes), ctr("T")])[-1]


@when("la journée du {ouverte} est ouverte et qu'on demande de fermer le {demandee}, {passe}")
def situer(context, ouverte, demandee, passe):
    fermee = {"déjà fermé": True, "non fermé": False}[passe]
    context.reponse = appeler([clo("S", aaaammjj(demandee), aaaammjj(ouverte), fermee)])[0]


@when("on ouvre la banque le {jour}, jour ouvrable, alors qu'elle est {etat}")
def ouvrir(context, jour, etat):
    ouverte = {"neuve": None, "ouverte": "20261223"}[etat]
    context.reponse = appeler([sen(genre="OUV", ouverte=ouverte, jour=aaaammjj(jour), ouvrable="O")])[0]


@when("on ferme la journée avec {n:d} traitement(s) en cause")
def fermer_traitements(context, n):
    context.reponse = appeler([clo("C", manquants=n)])[0]


@when("on ferme la journée sans jour ouvrable suivant")
def fermer_dernier_jour(context):
    context.reponse = appeler([clo("C", suivante="")])[0]


@when("on ferme la journée avec un calendrier connu pour {jours:d} jours")
def fermer_calendrier(context, jours):
    fin = date(2026, 12, 24) + timedelta(days=jours)
    context.reponse = appeler([clo("C", suivante="20261224", fin=f"{fin:%Y%m%d}")])[0]


@when("on ferme la journée alors que le dernier envoi n'est pas écrit")
def fermer_envoi(context):
    context.reponse = appeler([clo("C", ecrit=False)])[0]


@when("on demande de fermer le {jour} au calendrier")
def fermer_jour(context, jour):
    context.reponse = appeler([sen(genre="CAL", jour=aaaammjj(jour), valeur="N")])[0]


@when("on demande une nouvelle valeur au {jour}")
def nouvelle_valeur(context, jour):
    context.reponse = appeler([sen(genre="PAR", jour=aaaammjj(jour), objet="CAL-JOURS-MINI", valeur="400")])[0]


@when("{demandeur} demande une action et {valideur} la valide")
def valider(context, demandeur, valideur):
    demande, validation = appeler([sen("A", agent=demandeur),
                                   sen("A", etape="V", agent=valideur, demandeur=demandeur)])
    assert demande == "00", demande
    context.reponse = validation


@when("on propose la durée {valeur}")
def proposer(context, valeur):
    context.reponse = appeler([typ("N", valeur, "1", "999")])[0]


@when("on lit un fichier de {lus:d} enregistrement(s) dont la fin annonce {annonces:d}")
def lire_nombre(context, lus, annonces):
    context.reponse = lire_fichier(annonces, lus)


@when("on lit un fichier sans enregistrement de fin")
def lire_coupe(context):
    context.reponse = lire_fichier(None, 3)


@when("on lit un fichier de version {version}")
def lire_version(context, version):
    context.reponse = lire_fichier(0, version=version)


@when("on additionne {a} et {b}")
def additionner(context, a, b):
    context.reponse = appeler([mnt("A", decimal(a), decimal(b))])[0]


@when("on arrondit {calcul}")
def arrondir(context, calcul):
    context.reponse = appeler([mnt("R", calcul=decimal(calcul))])[0]


@then("le compte rendu est {rc:d}")
def verifier_rc(context, rc):
    assert int(context.reponse.split(" ")[0]) == rc, context.reponse


@then("le compte rendu est {rc:d} et le code retour {code:d}")
def verifier_code(context, rc, code):
    assert [int(zone) for zone in context.reponse.split(" ")[:2]] == [rc, code], context.reponse


@then("le compte rendu est {rc:d} et le montant {montant}")
def verifier_montant(context, rc, montant):
    obtenu_rc, obtenu = montant_lu(context.reponse)
    assert (int(obtenu_rc), obtenu) == (rc, decimal(montant)), context.reponse
