# Journal des versions

Format : [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/). Numérotation : [SemVer](https://semver.org/lang/fr/), une version mineure par lot terminé, un correctif sinon. La façon de livrer est décrite dans [docs/LIVRAISON.md](docs/LIVRAISON.md).

## [Non publié]

Une base 0.1.0 se met à jour avec `python tools/base.py installer NOM`, puis les modules sont à précompiler de nouveau.

### Ajouté

- Un passage réussi dont le résultat est devenu faux est à refaire : la journée ne ferme pas avant (SOC-RG-05, spécification du socle 1.2). Table `TBSOCINV`.
- Le référentiel (`REF`) peut émettre des fichiers, comme le socle.
- Règles des personnes du référentiel, pas encore appelées par un traitement : identité, SIREN, majorité, justificatif, comparaison de deux identités, type de client, longueurs et caractères (REF-RG-02 à 05 et 08 à 10).
- Règles des comptes et des demandes, pas encore appelées par un traitement : calcul d'un IBAN, ouverture, mandats, états et clôture, délais, rubriques d'une demande, contrôle des deux personnes (REF-RG-06, 07, 12 à 18, 20, 22 à 25, 30 et 31, et les délais de 29).

### Modifié

- La base passe en version 5. Les programmes de la 0.1.0 refusent cette base, et ceux-ci refusent une base plus ancienne.
- Les outils acceptent plusieurs périmètres : noms, traçabilité, JCL, scripts de la base et modules d'accès.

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
