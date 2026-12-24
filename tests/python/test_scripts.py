"""Scripts de la base, lus sans Db2 : numéros et noms."""

import re

import pytest

import base

pytestmark = pytest.mark.technique("Normes communes et conception du socle, section 3")
SQL = {chemin.name: chemin.read_text(encoding="ascii") for _, chemin in base.scripts()}


def test_les_noms_suivent_la_norme():
    texte = "\n".join(SQL.values())
    noms = re.findall(r"CREATE (TABLE|SEQUENCE|TRIGGER) (\w+)", texte)
    formes = {"TABLE": r"TBSOC[A-Z]{3}", "SEQUENCE": r"SQSOC[A-Z]{3}", "TRIGGER": r"TRSOC[A-Z]{2}\d"}
    assert noms and [nom for genre, nom in noms if not re.fullmatch(formes[genre], nom)] == []
    contraintes = re.findall(r"CONSTRAINT (\w+)", texte)
    assert [c for c in contraintes if not re.fullmatch(r"(CK|FK|UQ)SOC[A-Z]{2}\d", c)] == []
    tous = [nom for _, nom in noms] + contraintes
    assert len(tous) == len(set(tous))


def test_chaque_colonne_porte_l_objet_de_sa_table():
    for table, corps in re.findall(r"CREATE TABLE TBSOC(\w{3}) \((.*?)\);", SQL["SOC001-tables.sql"], re.S):
        colonnes = re.findall(r"^  (\w+) +(?:CHAR|VARCHAR|DATE|TIMESTAMP|\w*INT\w*)\b", corps, re.M)
        assert colonnes and [c for c in colonnes if not c.startswith(f"{table}_")] == [], table


@pytest.mark.parametrize("noms", [["SOC002-b.sql"], ["SOC001-a.sql", "SOC003-c.sql"], ["SOC001-a.sql", "SOC001-b.sql"],
                                  ["autre.sql"], [f"SOC001-{'a' * 40}.sql"]])
def test_numeros_et_noms_refuses(tmp_path, noms):
    for nom in noms:
        (tmp_path / nom).write_text("")
    with pytest.raises(base.ErreurBase):
        base.scripts(tmp_path)


@pytest.mark.parametrize("nom", ["", "soctest", "SOC TEST", "SOCTEST;", "NEUFLETTR"])
def test_nom_de_base_refuse(nom):
    with pytest.raises(base.ErreurBase, match="nom de base"):
        base.executer(nom, "VALUES 1;")
