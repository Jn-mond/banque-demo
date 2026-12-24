# Cadrage de la banque démo

- Statut : **validé le 23/12/2026**
- Méthode : [SDD puis TDD](METHODE.md)

## 1. But

Montrer une petite banque qui fonctionne de bout en bout : un client ouvre un compte, reçoit et envoie de l'argent, et chaque centime se retrouve en comptabilité.

C'est une démonstration. Il n'y a ni agrément, ni client réel, ni raccordement à une place de paiement : ces échanges sont simulés et signalés comme tels.

## 2. Périmètre

| Inclus | Exclu |
| --- | --- |
| Clients, comptes, mandataires, oppositions, saisies, comptes inactifs, successions | Crédits |
| Tenue de compte et comptabilité en partie double | Cartes et distributeurs |
| Virements émis, reçus, internes, retournés, instantanés | Chèques |
| Prélèvements SEPA | Titres et épargne réglementée |
| Arrêté de compte, découverts, incidents, relevés, réclamations | Opérations dans une autre devise que l'euro |
| Filtrage des sanctions, fraude, droits d'accès, piste d'audit | Raccordement réel à une place |
| Déclarations réglementaires simulées | Envoi réel à une autorité |

Faire entrer un sujet exclu demande une décision écrite et une mise à jour de ce document.

## 3. Décisions de départ

Ce sont les choix qui coûteraient cher à changer plus tard. Une fois validés, chacun devient un ADR.

| N° | Décision | Raison |
| --- | --- | --- |
| D-01 | Un seul propriétaire par donnée. Les autres périmètres la lisent, sans la modifier | Pas de copies qui divergent |
| D-02 | Identifiants internes stables pour le client et le compte, distincts de l'IBAN | L'IBAN est une donnée, pas une clé technique |
| D-03 | Tout mouvement d'argent est une écriture en partie double, équilibrée dès sa création | L'argent ne peut ni apparaître ni disparaître |
| D-04 | Une écriture n'est jamais modifiée ni effacée : on la contre-passe | Piste d'audit complète |
| D-05 | Le solde d'un compte égale toujours la somme de ses écritures. Le solde enregistré est contrôlé chaque jour | Un écart se voit le jour même |
| D-06 | Une seule date comptable, fournie par le socle. Aucun programme métier n'utilise la date système pour décider | Rejeu et tests possibles |
| D-07 | Chaque opération porte une référence unique. La rejouer n'a pas de second effet | Pas de double paiement |
| D-08 | Montants en décimal exact, jamais en virgule flottante. Règle d'arrondi écrite dans chaque spécification | Pas de centime perdu |
| D-09 | Euro seul, mais le code devise figure dans tous les formats | Ouverture possible sans refaire les fichiers |
| D-10 | Échanges entre périmètres par contrats versionnés, testés des deux côtés | Un changement ne casse pas le voisin en silence |
| D-11 | Db2 pour les clients, comptes et écritures ; fichiers séquentiels pour les échanges de nuit | Usage courant sur mainframe |
| D-12 | SQL limité à ce que Db2 LUW et Db2 pour z/OS acceptent tous les deux | Portage vers z/OS |
| D-13 | COBOL compilé par GnuCOBOL (strict IBM) et par Visual COBOL, sans avertissement. Exception : les programmes avec SQL, tant qu'un précompilateur commun n'est pas validé | Deux compilateurs repèrent plus d'écarts qu'un seul |
| D-14 | Données synthétiques seulement. Les données personnelles sont repérées dans chaque spécification, avec leur durée de conservation | RGPD, même en démonstration |
| D-15 | Droits par rôle ; toute action sensible demande deux personnes et laisse une trace | Séparation des tâches |
| D-16 | Tout traitement se relance sans intervention manuelle sur les données | Exploitation sûre |
| D-17 | Les périmètres qui partagent la base du socle sont dans le dépôt `BanqueDemo`, avec le cadrage, les normes, les contrats et l'orchestration. `VirementSepa` garde le sien. Modifiée le 24/12/2026 (section 10) | Une seule transaction, une seule version à livrer |

## 4. Périmètres et préfixes

Un préfixe de trois lettres par périmètre, pour les programmes, les copybooks et les règles.

| Préfixe | Périmètre | Propriétaire de |
| --- | --- | --- |
| `SOC` | Socle | Date comptable, calendrier, paramètres, contrats |
| `REF` | Référentiel clients et comptes | Clients, comptes, mandataires, oppositions |
| `CGE` | Tenue de compte et comptabilité générale | Écritures, soldes, plan de comptes |
| `VIR` | Virements | Ordres de virement et messages |
| `FIL` | Filtrage, fraude et audit | Alertes, décisions, traces |
| `ARR` | Arrêté de compte | Intérêts, frais, relevés, incidents |
| `PRE` | Prélèvements SEPA | Mandats et ordres de prélèvement |
| `INS` | Instantané et consultation en ligne | Aucune donnée propre à ce stade |
| `DEC` | Déclarations simulées | États produits |

## 5. Reprise de l'existant

Tout élément repris passe par la méthode : règle spécifiée, test, puis code aux normes.

| Projet | Décision | À reprendre | À ne pas reprendre |
| --- | --- | --- | --- |
| `VirementSepa` 0.6.0 | Garder | Le projet entier, sa CI, ses normes | Son fichier de comptes, remplacé par `REF` et `CGE` à la phase 3 |
| `MouvementBancaire` | Règles et tests | Motifs de rejet 01 à 06, contrôle d'intégrité, scénarios de test | `PGMTRAIT` et les scripts. Compte de 10 caractères, sans IBAN dans les mouvements ni contrepartie |
| `CBS-COBOL-ZOS-V4` | Modèle de données | Notions de client, compte et mouvement ; scénario de consultation | Programmes et JCL : nom de programme de 9 caractères, `BREXIT` mal employé, tables non définies |
| `C:\CBS\CBS-COBOL-V1` et base `CBSDEV` | Étudier table par table en phases 1, 2 et 6 | 25 tables, 28 liens entre tables, contrôles de valeurs, champs réglementaires du client, principe d'un module d'accès par table | IBAN comme clé du compte (D-02), écriture à un seul compte (D-03), soldes modifiables (D-05), base en UTF-8, `CURRENT DATE` par défaut (D-06), noms de programmes hors norme |
| `BanqueTraitement` | Archiver | Rien | Version antérieure probable de `MouvementBancaire`, à confirmer avant tout déplacement |

Aucun de ces dossiers n'est supprimé. `MouvementBancaire`, `CBS-COBOL-ZOS-V4`, `C:\CBS` et `BanqueTraitement` ne sont pas sous Git : en faire une sauvegarde avant d'y toucher.

## 6. Feuille de route

Chaque phase commence par sa spécification validée et finit par une version livrée.

| Phase | Contenu | Terminée quand |
| --- | --- | --- |
| 0. Socle | Décisions, normes communes, date comptable, Db2, double compilation, CI | Un programme témoin passe toute la chaîne, base comprise |
| 1. `REF` | Clients, comptes, mandataires, statuts, oppositions | Un compte s'ouvre, se bloque et se clôture, avec sa trace |
| 2. `CGE` | Écritures, soldes, plan de comptes, balance du jour | La balance est équilibrée après des semaines simulées |
| 3. `VIR` | Raccordement, virements internes, reçus et retournés, rapprochement, heure limite | Chaque virement a sa contrepartie et se rapproche du relevé simulé |
| 4. `FIL` | Sanctions, fraude, droits, piste d'audit | Aucun virement ne part sans filtrage |
| 5. `ARR` | Intérêts, frais, découverts, incidents, relevés, réclamations | Un trimestre est arrêté et le relevé égale les écritures |
| 6. `PRE` | Mandats, prélèvements émis et reçus, rejets et remboursements | Un prélèvement contesté est remboursé et comptabilisé |
| 7. `INS` | Virement instantané, vérification du bénéficiaire, consultation en ligne | Un virement aboutit ou échoue dans le délai spécifié |
| 8. `DEC` et validation | Déclarations simulées, volumes, plan de secours, essai z/OS | La démonstration complète se rejoue de zéro |

Les droits et la piste d'audit sont complétés en phase 4, mais chaque phase trace ses propres actions dès le départ (D-15).

## 7. Environnements

| Usage | Outil | État au 23/12/2026 |
| --- | --- | --- |
| Compilation et CI | GnuCOBOL sous Docker | En service dans `VirementSepa` |
| Second compilateur | Rocket Visual COBOL | Essayé avec `VirementSepa` : mêmes résultats que GnuCOBOL (son ADR 0002) |
| Base de données | Db2 LUW 12.1 | Installé (12.1.4 Community), essayé avec Visual COBOL le 23/12/2026 |
| CICS et JCL | Aucun outil trouvé sur le poste | À décider avant la phase 7 |
| z/OS | IBM Z Xplore pour apprendre ; essai IBM Z ou ZD&T Personal Edition pour valider | Aucun accès. Conditions et prix à vérifier |

Tant qu'il n'a pas tourné sur z/OS, le JCL est livré avec la mention « non exécuté ».

## 8. Risques

| Risque | Réponse |
| --- | --- |
| Pas d'accès z/OS complet | Code portable dès le départ, écarts connus notés, essai regroupé en phase 8 |
| Db2 LUW et Db2 pour z/OS diffèrent | D-12, et relecture du SQL avec la documentation z/OS |
| Périmètre qui grossit | Liste des exclus, spécification validée avant tout code |
| Règles réglementaires mal comprises | Source officielle citée pour chaque règle ; pas de source, pas de règle |
| Raccorder `VirementSepa` casse une chaîne en production | Tests de contrat, et comparaison ancienne et nouvelle version sur les mêmes données |

## 9. Ce que vaut une validation

Valider ce document fixe le périmètre (section 2), les décisions D-01 à D-17 et l'ordre des phases. On peut encore les changer, mais par une décision écrite qui en mesure le coût, jamais au fil du code.

## 10. Décisions modifiées

| Date | Décision | Avant | Maintenant | Coût mesuré |
| --- | --- | --- | --- | --- |
| 24/12/2026 | D-17 | Un dépôt Git par périmètre | Un seul dépôt pour les périmètres qui partagent la base du socle | Aucun code à déplacer : seul le socle existe. En échange, ces périmètres sont livrés ensemble, et la CI s'allonge à chaque nouveau périmètre |

Raison : `REF` valide ses données dans la même transaction que la date comptable et la trace du socle. Avec deux dépôts, chaque changement du socle demanderait deux livraisons accordées. D-01 ne change pas : chaque périmètre reste seul à écrire dans ses tables.
