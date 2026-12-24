# Journal des versions

Format : [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/). Numérotation : [SemVer](https://semver.org/lang/fr/), une version mineure par lot terminé, un correctif sinon. La façon de livrer est décrite dans [docs/LIVRAISON.md](docs/LIVRAISON.md).

## [Non publié]

## [0.1.0] - 2026-12-24

Premier lot du socle. Première version : aucune donnée à reprendre. La base s'installe avec `tools/base.py`.

### Ajouté

- Date comptable, ouverture et fermeture de la journée (`PGSOCFER`), calendrier et jours fériés.
- Actions sensibles à deux personnes (`PGSOCACT`) : une personne demande, une autre valide.
- Fichiers `JOURNEE` et `CALENDRIER` (`PGSOCEMI`) : enveloppe, version et numéro d'envoi.
- Paramètres datés, références uniques, trace de chaque passage.
- Base Db2 : tables, déclencheurs, droits et paramètres, installés par des scripts numérotés.
- 22 règles de gestion, toutes testées. Même source compilé par GnuCOBOL et par Visual COBOL.
- Livraison : archive construite une seule fois, recettée, puis publiée après approbation.

### Documentation

- Cadrage, méthode, spécification et conception du socle.
- Spécification du référentiel clients et comptes, lot 1. Son code n'est pas commencé.

### Limites connues

- Les JCL n'ont pas été exécutés : le socle n'a pas tourné sur z/OS.
- La recette automatique utilise GnuCOBOL. Visual COBOL se vérifie sur le poste, avec `tools/visualcobol.ps1`.
