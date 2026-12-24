# Banque démo

Banque de démonstration en COBOL, construite périmètre par périmètre. Toutes les données sont synthétiques.

**État : cadrage validé le 23/12/2026.** La spécification du socle est validée le 23/12/2026. Db2 est essayé avec Visual COBOL ; GnuCOBOL avec Db2 reste à essayer. Conception du socle validée. Construction en cours : étape 3 sur 7, base Db2 du socle.

| Document | Contenu |
| --- | --- |
| [Cadrage](docs/CADRAGE.md) | But, périmètre, décisions de départ, feuille de route |
| [Méthode](docs/METHODE.md) | SDD puis TDD : ordre des étapes et conditions de passage |
| [Spécification du socle, lot 1](docs/specs/SOC_LOT1.md) | Date comptable, calendrier, paramètres, échanges, traces, normes communes. Validée |
| [Conception du socle, lot 1](docs/conception/SOC_LOT1.md) | Tables, droits, programmes, fichiers, tests, ordre de construction. Validée |
| [Modèle de spécification](docs/modeles/SPECIFICATION.md) | À copier pour chaque lot |

Les textes de référence de l'EPC, du CFONB, de SWIFT et de l'ISO ne sont pas dans le dépôt : leurs droits sont réservés.

## Construire et tester

| Où | Commande | Ce qu'elle fait |
| --- | --- | --- |
| Linux ou WSL, GnuCOBOL 3.1.2 | `make ci` | Compile en mode IBM strict, lance tous les tests, met à jour la [matrice de traçabilité](docs/tracabilite.md) |
| Windows, Visual COBOL 11 | `powershell -ExecutionPolicy Bypass -File tools\visualcobol.ps1` | Compile le même source en dialecte Enterprise COBOL, lance les tests COBOL et les tests Python |
| Windows, Db2 12.1 démarré | `$env:SOC_DB2="1"; python -m pytest -q tests/python/test_base.py` | Crée une base jetable `SOCTEST`, tente chaque cas interdit, supprime la base. Moins de deux minutes |

Sans `SOC_DB2=1`, les tests de la base sont affichés comme non lancés.

Créer une base du socle : `python tools/base.py creer NOM`, puis `python tools/base.py installer NOM`. La seconde commande applique seulement les scripts de `sql/` qui manquent.

`make ci` demande les outils de `requirements-dev.txt`. Pour les prendre dans un environnement Python : `make ci PYTHON=chemin/vers/python`.
Le préfixe de chaque copie est inscrit dans [docs/PREFIXES.csv](docs/PREFIXES.csv).
