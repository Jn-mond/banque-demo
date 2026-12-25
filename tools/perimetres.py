"""Périmètres de la banque dont le code est dans ce dépôt : les trois lettres qui entrent dans chaque nom."""

PERIMETRES = ("SOC", "REF")
# Pour une expression régulière, à mettre entre parenthèses.
CODES = "|".join(PERIMETRES)
