"""Un fichier d'échange coupé, abîmé ou faux n'est jamais accepté."""

from decimal import Decimal

import pytest

from pilote import appeler, ctr, signe

CORPS = [Decimal("10.00"), Decimal("-2.50"), Decimal("0.01")]


def en_tete(contrat="JOURNEE", version="01.00", emetteur="SOC", jour="20261223", numero="000000001") -> str:
    return f"0{contrat:10}{version}{emetteur}{jour}{numero}"


def fin(nombre=3, total=Decimal("7.51")) -> str:
    return f"9{nombre:09}{signe(total, 15, 2)}"


def fichier(tete=None, corps=CORPS, queue=None) -> list[tuple[str, Decimal]]:
    return [(tete or en_tete(), Decimal(0)), *(("1", m) for m in corps), (queue or fin(), Decimal(0))]


def lire(lignes, **attendu) -> str:
    """Dernière réponse, après la fin du fichier."""
    return appeler([ctr("C", **attendu), *(ctr("L", texte, montant) for texte, montant in lignes), ctr("T")])[-1]


@pytest.mark.regle("SOC-RG-15")
def test_fichier_complet_accepte():
    assert lire(fichier()) == "00 00 A"
    assert lire(fichier(corps=[], queue=fin(0, Decimal(0)))) == "00 00 A"


@pytest.mark.regle("SOC-RG-15")
def test_coupe_a_chaque_endroit():
    complet = fichier()
    reponses = [lire(complet[:n]) for n in range(len(complet))]
    assert reponses == ["81 12 R", "86 12 R", "86 12 R", "86 12 R", "86 12 R"]


@pytest.mark.regle("SOC-RG-15")
@pytest.mark.parametrize(("lignes", "reponse"), [
    (fichier(queue=fin(4)), "88 16 R"), (fichier(queue=fin(2)), "88 16 R"),
    (fichier(queue=fin(total=Decimal("7.52"))), "89 16 R"), (fichier(queue=fin(total=Decimal("-7.51"))), "89 16 R"),
    (fichier(queue="9" + "ABC"), "87 12 R"),
    ([*fichier(), ("1", Decimal(0))], "78 12 R"), ([*fichier(), (fin(), Decimal(0))], "78 12 R"),
    (fichier()[1:], "81 12 R"), ([fichier()[0], *fichier()], "85 12 R"),
    ([fichier()[0], (" ", Decimal(0)), fichier()[-1]], "85 12 R"),
    (fichier(en_tete(jour="20261232")), "82 12 R"), (fichier(en_tete(numero="000000000")), "82 12 R"),
    (fichier(en_tete(numero="00000001 ")), "82 12 R"), (fichier(en_tete(emetteur="   ")), "82 12 R"),
    (fichier(en_tete("CALENDRIER")), "83 12 R"),
    (fichier(corps=[Decimal("9999999999999.99")] * 3, queue=fin(total=Decimal("29999999999999.97"))), "00 00 A"),
])
def test_fichiers_abimes(lignes, reponse):
    assert lire(lignes) == reponse


@pytest.mark.regle("SOC-RG-15")
def test_avant_la_premiere_ouverture():
    assert lire(fichier(en_tete(jour="00010101"))) == "00 00 A"


@pytest.mark.regle("SOC-RG-16")
@pytest.mark.parametrize(("version", "reponse"), [
    ("01.00", "00 00 A"), ("01.03", "00 00 A"), ("01.99", "00 00 A"), ("02.00", "84 12 R"), ("00.99", "84 12 R"),
    ("1.0  ", "84 12 R"), ("01,00", "84 12 R"), ("01.0A", "84 12 R")])
def test_versions(version, reponse):
    assert lire(fichier(en_tete(version=version))) == reponse


@pytest.mark.regle("SOC-RG-16")
def test_la_reserve_n_est_pas_controlee():
    lignes = [(texte.ljust(80, "Z") if texte[0] == "1" else f"{texte}ZZZ", montant) for texte, montant in fichier()]
    assert lire(lignes) == "00 00 A"


@pytest.mark.regle("SOC-RG-15")
def test_un_refus_dure_jusqu_au_fichier_suivant():
    lignes = [ctr("L", texte, montant) for texte, montant in fichier()]
    reponses = appeler([ctr("C"), lignes[1], *lignes, ctr("T"), ctr("C"), *lignes, ctr("T")])
    assert set(reponses[1:8]) == {"81 12 R"}
    assert reponses[-1] == "00 00 A"


@pytest.mark.regle("SOC-RG-15")
def test_appels_dans_le_desordre():
    assert appeler([ctr("L", en_tete())]) == ["80 12 R"]
    assert appeler([ctr("C"), ctr("?")])[-1] == "80 12 R"
    assert appeler([ctr("C", contrat="")])[-1] == "80 12 R"
    assert lire(fichier()[:1] * 1) == "86 12 R"
    accepte = [ctr("C"), *(ctr("L", t, m) for t, m in fichier()), ctr("T")]
    assert appeler([*accepte, ctr("T")])[-1] == "80 12 R"
