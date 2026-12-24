# Banque démo

Banque de démonstration en COBOL, construite périmètre par périmètre. Toutes les données sont synthétiques.

**État : cadrage validé le 23/12/2026.** La spécification du socle est validée le 23/12/2026. Db2 est essayé avec Visual COBOL et avec GnuCOBOL. Conception du socle validée. Construction en cours : étape 6 sur 7, `PGSOCFER` et `PGSOCEMI`, la fermeture de la journée et ses fichiers.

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
| Windows, Visual COBOL 11 et Db2 démarré | `$env:SOC_DB2="1"; python -m pytest -q tests/python/test_acces.py -k "not compte_rendu_sql and not dates_de_db2"` | Crée une base jetable `SOCACCES`, compile les modules d'accès, les appelle, supprime la base. Moins de trois minutes. Les deux tests écartés sont faits par `visualcobol.ps1` |
| Windows, Visual COBOL 11 et Db2 démarré | `$env:SOC_DB2="1"; python -m pytest -q tests/python/test_pgsocact.py` | Crée une base jetable `SOCACTIO`, installe la banque avec `PGSOCACT`, provoque refus et pannes, supprime la base. Cinq minutes |
| Windows, Visual COBOL 11 et Db2 démarré | `$env:SOC_DB2="1"; python -m pytest -q tests/python/test_pgsocfer.py` | Crée une base jetable `SOCJOURN`, ferme les journées du 23/12/2026 au 04/01/2027, provoque refus et pannes, supprime la base. Quatre minutes |

Sans `SOC_DB2=1`, les tests de la base sont affichés comme non lancés.

Créer une base du socle : `python tools/base.py creer NOM`, puis `python tools/base.py installer NOM`. La seconde commande applique seulement les scripts de `sql/` qui manquent.

Fermer une journée et écrire les fichiers `JOURNEE` et `CALENDRIER` : `python tools/journee.py fermer PROGRAMMES CONNEXION SORTIE AAAAMMJJ`. Réécrire seulement les fichiers : `python tools/journee.py emettre PROGRAMMES CONNEXION SORTIE`.

`make ci` demande les outils de `requirements-dev.txt`. Pour les prendre dans un environnement Python : `make ci PYTHON=chemin/vers/python`.
Le préfixe de chaque copie est inscrit dans [docs/PREFIXES.csv](docs/PREFIXES.csv).
