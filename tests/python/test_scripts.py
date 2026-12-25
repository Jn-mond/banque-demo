"""Scripts et modules de la base, lus sans Db2 : numéros et noms."""

import hashlib
import re

import pytest

import acces
import base
from perimetres import CODES

pytestmark = pytest.mark.technique("Normes communes et conception du socle, section 3")
SQL = {chemin.name: chemin.read_text(encoding="ascii") for _, chemin in base.scripts()}


def test_les_noms_suivent_la_norme():
    """Un script ne crée que des objets de son périmètre, et un nom ne sert qu'une fois, sauf s'il a été retiré."""
    presents = set()
    for script, texte in SQL.items():
        p = script[:3]
        formes = {"TABLE": rf"TB{p}[A-Z]{{3}}", "SEQUENCE": rf"SQ{p}[A-Z]{{3}}", "TRIGGER": rf"TR{p}[A-Z]{{2}}\d",
                  "CONSTRAINT": rf"(CK|FK|UQ){p}[A-Z]{{2}}\d"}
        for retire, genre, nom in re.findall(
                r"(?:CREATE|(DROP)|ADD|^ ) (TABLE|SEQUENCE|TRIGGER|CONSTRAINT) (\w+)", texte, re.M):
            assert re.fullmatch(formes[genre], nom), (script, nom)
            assert (nom in presents) is bool(retire), (script, nom)
            (presents.discard if retire else presents.add)(nom)
        assert len(re.findall(r"\bCONSTRAINT\b", texte)) == len(re.findall(r"(?:DROP|ADD|^ ) CONSTRAINT", texte, re.M))
    assert len(presents) > 80


def test_chaque_colonne_porte_l_objet_de_sa_table():
    tables = re.findall(rf"CREATE TABLE TB(?:{CODES})(\w{{3}}) \((.*?)\);", "\n".join(SQL.values()), re.S)
    assert len(tables) == sum(texte.count("CREATE TABLE") for texte in SQL.values())
    for table, corps in tables:
        colonnes = re.findall(r"^  (\w+) +(?:CHAR|VARCHAR|DATE|TIMESTAMP|\w*INT\w*)\b", corps, re.M)
        assert colonnes and [c for c in colonnes if not c.startswith(f"{table}_")] == [], table


@pytest.mark.parametrize("noms", [["SOC002-b.sql"], ["SOC001-a.sql", "SOC003-c.sql"], ["SOC001-a.sql", "SOC001-b.sql"],
                                  ["autre.sql"], ["XYZ001-a.sql"], ["SOC001-a.sql", "REF001-b.sql"],
                                  [f"SOC001-{'a' * 40}.sql"]])
def test_numeros_et_noms_refuses(tmp_path, noms):
    for nom in noms:
        (tmp_path / nom).write_text("")
    with pytest.raises(base.ErreurBase):
        base.scripts(tmp_path)


@pytest.mark.parametrize("nom", ["", "soctest", "SOC TEST", "SOCTEST;", "NEUFLETTR"])
def test_nom_de_base_refuse(nom):
    with pytest.raises(base.ErreurBase, match="nom de base"):
        base.executer(nom, "VALUES 1;")


def test_les_scripts_se_suivent_par_numero_et_non_par_nom(tmp_path):
    for nom in ("SOC001-a.sql", "SOC002-b.sql", "REF003-c.sql"):
        (tmp_path / nom).write_text("")
    assert [chemin.name[:6] for _, chemin in base.scripts(tmp_path)] == ["SOC001", "SOC002", "REF003"]


def test_un_script_livre_ne_change_plus():
    """Une base installée ne le relirait pas : elle resterait différente d'une base neuve, sans que rien ne le dise."""
    livres = {
        "SOC001-tables.sql": "7e71881c193e38188e88095c55d5066f895553440727c2b1b8ce63bcefe06eb1",
        "SOC002-declencheurs.sql": "1c0872832ffeba89561946cbdd1c011f6961bf7b3323ffa2abc8a5c07d095097",
        "SOC003-droits.sql": "4b7466afe9c7fc68ecdc16c590b40ba3a7012857f49818171a71f42cd0b44bdd",
        "SOC004-parametres.sql": "a0e838957c3cf19691779a666ec7a591916e305b25484bd55950c4f76ea3fcb6",
    }
    assert {nom: hashlib.sha256(SQL[nom].encode("ascii")).hexdigest() for nom in livres} == livres


@pytest.mark.parametrize("nom", ["DAXYZABC", "DASOCAB", "SPREFABC", "DAREFABCD"])
def test_nom_de_module_refuse(tmp_path, nom):
    (tmp_path / f"{nom}.sqb").write_text("")
    with pytest.raises(base.ErreurBase, match=f"nom de module refusé : {nom}"):
        acces.precompiler("SOCNEANT", tmp_path, tmp_path)


def test_les_programmes_attendent_la_version_du_depot():
    source = (base.RACINE / "src/base/DASOCCNX.sqb").read_text(encoding="ascii")
    assert re.findall(r"W-VERSION-ATTENDUE +PIC 9\(4\) VALUE (\d+)\.", source) == [str(len(SQL))]
