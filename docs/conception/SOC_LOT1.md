# Conception — Socle (`SOC`), lot 1

- Statut : **validée le 23/12/2026**
- Du 23/12/2026, pour la [spécification](../specs/SOC_LOT1.md) 1.1. Mise à jour le 25/12/2026 pour la 1.2, avec la section 9 de la [conception du référentiel](REF_LOT1.md)
- Ce document ne contient pas de code. Il fixe les tables, les programmes, les fichiers et les tests

## 1. Vue d'ensemble

```
 SOCDEM (demande d'un agent) ──► PGSOCACT ──┐
                                            ├──► base Db2, schéma SOC ──► PGSOCEMI ──► JOURNEE
 SOCPRM (date à fermer) ───────► PGSOCFER ──┘                                      └─► CALENDRIER
```

| Programme | Rôle | Quand |
| --- | --- | --- |
| `PGSOCACT` | Reçoit une action sensible ou sa validation, et l'applique si elle est validée | À la demande |
| `PGSOCFER` | Ferme la journée et ouvre la suivante. **C'est le programme témoin** | Chaque soir |
| `PGSOCEMI` | Écrit les fichiers `JOURNEE` et `CALENDRIER` à partir de la base | Après chacun des deux autres |

La base est mise à jour par un programme, et les fichiers sont écrits par un autre. Une panne entre les deux ne perd donc rien : relancer `PGSOCEMI` réécrit les mêmes fichiers.

## 2. Décisions de conception

| N° | Décision | Pourquoi |
| --- | --- | --- |
| C-01 | La journée ouverte tient dans une table d'**une seule ligne**. Les journées fermées s'ajoutent dans une autre | Deux journées ouvertes deviennent impossibles, même par erreur de programme |
| C-02 | Fermer commence par verrouiller cette ligne. Enregistrer une opération la verrouille aussi, en partage | Aucune opération ne peut se glisser dans une journée qui ferme |
| C-03 | SQL **statique**. Le compte d'exécution a le droit d'exécuter nos modules, et aucun droit direct sur les tables | Ce que nos modules ne savent pas faire est impossible, par exemple effacer une trace. Même principe sur z/OS |
| C-04 | Des déclencheurs refusent les cas interdits | Seconde barrière, qui vaut aussi pour le propriétaire des tables |
| C-05 | Un fichier `SOCDEM` contient **une seule** action | Elle est acceptée ou refusée en entier. Pas de fichier à moitié pris |
| C-06 | Un envoi refusé n'est pas compté comme pris : son numéro reste attendu | L'émetteur corrige et renvoie le même numéro |
| C-07 | Le contenu d'un envoi est reconnu par une empreinte SHA-256, calculée par Db2 | Reconnaître un même numéro avec un autre contenu, sans garder deux fois le fichier |
| C-08 | La numérotation des références se fait dans la même transaction que l'opération | Un doublon est impossible, et une transaction annulée n'a jamais montré son numéro |
| C-09 | Base en ISO 8859-15 | Un caractère, une position (essai du 23/12/2026) |
| C-10 | Attente maximale d'un verrou : 30 secondes, réglée dans la base | Sur Db2 LUW, l'attente est illimitée par défaut |
| C-11 | Tout script nomme sa base et vérifie qu'il y est, avant le premier ordre | Pendant les essais, des tables ont été créées par erreur dans la base par défaut du poste. Elles ont été retirées |
| C-12 | Un traitement note son début en retenant la date ouverte, en partage | Il est vu par la fermeture, ou il reçoit la date suivante. Il ne peut pas passer entre les deux |
| C-13 | Un nouvel envoi n'est créé que si le précédent du même contrat a été écrit | Sinon un numéro manquerait, et tous les lecteurs s'arrêteraient |

## 3. Noms

La norme type (2) + application (3) + objet (3) est étendue à la base. **Quatre types s'ajoutent** :

| Type | Composant |
| --- | --- |
| `DA` | Sous-programme d'accès aux données : le seul à contenir du SQL. Terme déjà employé dans le projet `C:\CBS` |
| `TB` | Table |
| `TR` | Déclencheur |
| `SQ` | Séquence |

- Scripts : le périmètre, un numéro et un titre, comme `SOC005-perimetres.sql`. Une base a une seule version : la numérotation est la même pour tous les périmètres. Un script livré ne change plus ; une correction est un nouveau script.
- Contraintes : `CK`, `FK` ou `UQ`, puis `SOC`, les deux premières lettres de la table et un chiffre.
- Colonnes : les trois lettres de l'objet, comme `CAL_DATE` dans `TBSOCCAL`. La variable hôte ajoute `H-` : `H-CAL-DATE`.
- Une copie porte les six caractères du composant qu'elle sert. Deux composants appelés n'ont donc jamais les mêmes six caractères : `SPSOCxxx` et `DASOCxxx` ne partagent aucun objet. Un programme principal n'est pas appelé : `PGSOCACT` peut avoir l'objet de `DASOCACT`.
- Préfixe des données d'une copie : la première lettre de l'application et l'objet. `CPSOCCAL` donne `SCAL-`. Il est unique dans la banque, car `VirementSepa` emploie déjà `CAL-`, `PRM-` et `REJ-`.

## 4. Tables

Schéma `SOC`. Toutes les colonnes sont obligatoires, sauf mention « facultatif ». Les heures sont des `TIMESTAMP` et ne décident d'aucune règle. Avant la première ouverture, une date comptable obligatoire vaut `0001-01-01`.

### Journée et calendrier

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBSOCCOU` journée ouverte | `COU_CLE CHAR(1)` clé, `COU_DATE DATE`, `COU_PASSAGE BIGINT` | `COU_CLE` vaut toujours `1`. La date existe au calendrier, le passage existe |
| `TBSOCJOU` journées fermées | `JOU_DATE DATE` clé, `JOU_SUIVANTE DATE`, `JOU_PASSAGE BIGINT`, `JOU_HEURE` | La suivante est après la date. Le passage existe |
| `TBSOCCAL` calendrier | `CAL_DATE DATE` clé, `CAL_OUVRE CHAR(1)` | `O` ou `N` |

L'état d'une journée n'est pas une colonne : il est donné par la table où elle se trouve. Il ne peut donc pas se contredire.

### Paramètres et traitements attendus

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBSOCPAR` définition | `PAR_CODE CHAR(16)` clé, `PAR_TYPE CHAR(1)`, `PAR_MINI VARCHAR(50)` facultatif, `PAR_MAXI VARCHAR(50)` facultatif | Type `N` nombre entier, `M` montant, `D` date, `T` texte |
| `TBSOCLIS` valeurs admises d'un texte | `LIS_CODE CHAR(16)`, `LIS_VALEUR VARCHAR(50)`, clé sur les deux | Le paramètre existe |
| `TBSOCVAL` valeurs datées | `VAL_CODE CHAR(16)`, `VAL_EFFET DATE`, clé sur les deux, `VAL_VALEUR VARCHAR(50)`, `VAL_ACTION CHAR(21)` | Le paramètre existe, et l'action est **validée** |
| `TBSOCATT` traitements attendus | `ATT_TRAIT CHAR(8)`, `ATT_DEBUT DATE`, clé sur les deux, `ATT_FIN DATE` facultatif, `ATT_ACTION CHAR(21)` | La fin n'est pas avant le début, et l'action est **validée**. La fin est le dernier jour où le traitement est attendu |

Les **définitions** de paramètres arrivent par un script de livraison, avec le programme qui les utilise. Les **valeurs** arrivent par une action validée par deux personnes. Le lot 1 a un seul paramètre : `CAL-JOURS-MINI`, nombre entier de 366 à 3650, valeur 400.

### Traces

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBSOCPAS` début d'un passage | `PAS_NUMERO BIGINT` clé, `PAS_TRAIT CHAR(8)`, `PAS_VERSION CHAR(11)`, `PAS_DATE DATE` facultatif avant la première ouverture, `PAS_HEURE` | Numéro donné par la séquence `SQSOCPAS` |
| `TBSOCFIN` fin d'un passage | `FIN_NUMERO BIGINT` clé, `FIN_HEURE`, `FIN_CODE SMALLINT`, `FIN_LUS BIGINT`, `FIN_ECRITS BIGINT` | Le début existe. Code 0, 4, 12 ou 16 |
| `TBSOCINV` passage à refaire | `INV_NUMERO BIGINT` clé, le passage à refaire, `INV_PASSAGE BIGINT`, celui qui l'a rendu faux | Le premier est fini, le second existe, et ils sont différents |

### Actions sensibles

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBSOCACT` demande | `ACT_REF CHAR(21)` clé, `ACT_TYPE CHAR(3)`, `ACT_AGENT CHAR(6)`, `ACT_CLE VARCHAR(35)`, `ACT_PASSAGE BIGINT` | Type `CAL`, `PAR`, `ATT` ou `OUV`. Agent et clé uniques ensemble |
| `TBSOCDET` détail | `DET_REF CHAR(21)`, `DET_LIGNE INTEGER`, clé sur les deux, `DET_SENS CHAR(1)`, `DET_OBJET CHAR(16)`, `DET_DATE DATE`, `DET_VALEUR VARCHAR(50)` | La demande existe. Sens `A` ajouter ou `X` annuler |
| `TBSOCDEC` validation | `DEC_REF CHAR(21)` clé, `DEC_DEMANDEUR CHAR(6)`, `DEC_VALIDEUR CHAR(6)`, `DEC_CLE VARCHAR(35)`, `DEC_PASSAGE BIGINT` | **Le valideur diffère du demandeur**, et le demandeur est bien celui de la demande. Valideur et clé uniques ensemble |
| `TBSOCREJ` refus | `REJ_PASSAGE BIGINT` clé, `REJ_AGENT CHAR(6)`, `REJ_CLE VARCHAR(35)`, `REJ_MOTIF CHAR(2)` | Le passage existe |

### Services communs

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBSOCCPT` compteur de références | `CPT_PERIMETRE CHAR(3)`, `CPT_DATE DATE`, clé sur les deux, `CPT_DERNIER BIGINT` | De 1 à 9 999 999 999 |
| `TBSOCENV` envois | `ENV_CONTRAT CHAR(10)`, `ENV_EMETTEUR CHAR(3)`, `ENV_NUMERO INTEGER`, clé sur les trois, `ENV_DATE DATE`, `ENV_EMPREINTE CHAR(64)` facultatif pour un envoi émis par `SOC` ou `REF`, `ENV_PASSAGE BIGINT` | Numéro de 1 à 999 999 999 |
| `TBSOCECR` envois écrits | `ECR_CONTRAT CHAR(10)`, `ECR_NUMERO INTEGER`, clé sur les deux, `ECR_PASSAGE BIGINT` | Le passage existe |
| `TBSOCVER` version de la base | `VER_NUMERO INTEGER` clé, `VER_SCRIPT CHAR(40)`, `VER_HEURE` | — |

### Déclencheurs

| Tables | Ce qui est refusé | Code Db2 |
| --- | --- | --- |
| `PAS`, `FIN`, `INV`, `ACT`, `DET`, `DEC`, `REJ`, `JOU`, `ENV`, `ECR` | Toute modification, tout effacement | 75001 |
| `CAL` | Effacer un jour. Ajouter ou modifier un jour qui ne suit pas la journée ouverte | 75002 |
| `VAL` | Modifier. Ajouter ou annuler une valeur dont la date d'effet ne suit pas la journée ouverte | 75002 |
| `ATT` | Effacer. Ajouter un traitement dont le début ne suit pas la journée ouverte. Modifier autre chose que la fin, poser une fin antérieure à la journée ouverte, ou toucher à une fin dépassée | 75002 |
| `COU` | Effacer. Reculer, sauter un jour ouvrable, choisir un jour non ouvrable, avancer sans avoir inscrit la fermeture | 75003 |
| `JOU` | Inscrire la fermeture d'une autre journée que la journée ouverte | 75003 |
| `CPT` | Effacer. Reculer, ou ne pas avancer | 75004 |

Quand deux tables ont les mêmes deux premières lettres (`DET` et `DEC`, `PAR` et `PAS`), les numéros de contraintes et de déclencheurs se suivent.

Avant la première ouverture, il n'y a pas de journée ouverte : les refus 75002 ne s'appliquent pas, sauf l'interdiction d'effacer.

Annuler une valeur future efface sa ligne dans `TBSOCVAL`. La demande et sa validation restent dans les tables d'actions : c'est la trace demandée par SOC-RG-11.

## 5. Droits

| Compte | Droits | Usage |
| --- | --- | --- |
| Propriétaire | Tables, déclencheurs, modules | Livraison seulement |
| Exécution (`SOCEXE`) | Connexion, et exécution des modules `SOC` | Tous les traitements |

Aucun droit n'est laissé à tout le monde (`PUBLIC`) sur la base ni sur le schéma. Un test lit le catalogue de Db2 et échoue si `SOCEXE` a un droit direct sur une table, ou si un déclencheur manque.

La base est créée avec l'option `RESTRICTIVE` : `PUBLIC` ne reçoit rien. L'outil `tools/base.py` crée la base, puis applique les scripts de `sql/`, chacun une seule fois et dans une transaction. Une erreur annule le script entier.

**Limites.** Un administrateur de Db2 peut toujours retirer un déclencheur : cela se détecte, mais ne s'empêche pas. Le propriétaire peut aussi vider une table par `TRUNCATE`, qui ignore les déclencheurs (essai du 24/12/2026) ; `SOCEXE` ne le peut pas. Sur le poste de développement, les traitements tournent sous un compte administrateur : seule la seconde barrière agit alors. Les tests prennent l'identité de `SOCEXE` pour vérifier la première.

## 6. Sous-programmes

### Règles, sans SQL

Compilés en mode strict par GnuCOBOL et par Visual COBOL, sans avertissement.

| Nom | Rôle | Règles |
| --- | --- | --- |
| `SPSOCDAT` | Une date est réelle ; numéro de jour. Repris de `SPVIRDAT` | Toutes celles qui lisent une date |
| `SPSOCFET` | Dit si T2 est normalement ouvert à une date | RG-07 |
| `SPSOCCLO` | Décide : fermer, déjà fait, ou refuser | RG-01, 02, 03, 05, 08, 17 |
| `SPSOCSEN` | Contrôle une action : date d'effet, agents, contenu | RG-09, 11, 18 |
| `SPSOCTYP` | Contrôle une valeur selon son type et ses bornes | RG-12 |
| `SPSOCCTR` | Contrôle l'en-tête, la version, l'ordre des enregistrements et la fin d'un fichier | RG-15, 16 |
| `SPSOCMNT` | Additionne deux montants, arrondit un calcul | RG-21, 22 |

`SPSOCMNT` reçoit un résultat à dix décimales, `PIC S9(13)V9(10) COMP-3`. Ces 23 chiffres demandent l'option `ARITH(EXTEND)` d'Enterprise COBOL sur z/OS. Le mode strict de GnuCOBOL accepte la zone, mais refuse un nombre de plus de 18 chiffres écrit dans le code.

Précisions fixées à l'étape 2 de la construction :

- **Écriture d'une valeur de paramètre** : une seule forme admise, cadrée à gauche. Nombre : `30` ou `-5`, 13 chiffres au plus, sans zéro inutile. Montant : `12.50`, avec un point et toujours deux décimales. Date : `AAAAMMJJ`. Toute autre écriture (`030`, `12,5`, `+3`) est refusée : aucune n'est interprétée.
- Un nombre, un montant ou une date sans minimum ou sans maximum est une définition fausse : la valeur est refusée.
- `SPSOCCTR` est appelé pour chaque enregistrement. Un fichier refusé le reste, même si la suite est correcte.
- Mettre fin à un traitement attendu est permis à partir de la journée ouverte, comprise.
- Les 400 jours de SOC-RG-08 se comptent à partir de la journée qui s'ouvre.
- Un code agent a exactement six caractères, lettres majuscules ou chiffres : `agt001` et `AGT001` ne peuvent pas passer pour deux personnes.
- Un compteur contrôlé au maximum est décimal (`COMP-3`). En binaire (`COMP`), le dépassement dépend de l'option `TRUNC` du compilateur : un test l'a montré.
- Un compte rendu refusé a un numéro unique dans tout le socle : le motif gardé dans `TBSOCREJ` se comprend sans connaître le programme.

### Accès aux données, avec SQL

| Nom | Fonctions |
| --- | --- |
| `DASOCCNX` | Se connecter, vérifier la base et sa version, valider, annuler, se déconnecter. Poser un repère, et y revenir pour défaire un essai |
| `DASOCPAS` | Écrire le début en retenant la date ouverte, écrire la fin, donner les traitements attendus qui manquent, rendre un passage à refaire |
| `DASOCJOU` | Lire la date, la **retenir** en partage pour une opération, la verrouiller pour fermer, avancer, première ouverture |
| `DASOCCAL` | Lire un jour, chercher l'ouvrable suivant ou précédent, donner le dernier jour connu, poser un jour |
| `DASOCPAR` | Lire une définition, lire la valeur en vigueur, ajouter ou annuler une valeur |
| `DASOCATT` | Ajouter un traitement attendu, y mettre fin |
| `DASOCACT` | Enregistrer et relire une demande, enregistrer une validation ou un refus |
| `DASOCREF` | Donner la référence suivante |
| `DASOCENV` | Donner le dernier numéro, relire et enregistrer un envoi, noter qu'il est écrit, calculer l'empreinte |

Règles communes à ces modules :

1. Un module ne décide rien. Il rend un compte rendu : `00` fait, `04` aucune ligne, `08` doublon, `12` erreur. Le programme choisit la suite.
2. Seul `DASOCCNX` valide ou annule. Un module n'est jamais relancé seul.
3. Le code SQL et l'état SQL d'une erreur sont rendus au programme, qui les écrit dans son compte rendu.

Précisions fixées à l'étape 4 de la construction :

- `SPSOCSQL` traduit le code SQL en compte rendu, au même endroit pour tous les modules. Un avertissement de Db2 donne `12` : il n'est jamais ignoré. `SPSOCISO` passe une date de `AAAAMMJJ` à `AAAA-MM-JJ`, et inversement.
- Un module ne lit un nombre que dans la fonction qui s'en sert. L'appelant laisse les autres vides, et copier un nombre vide arrêterait le programme sous z/OS (S0C7).
- Sans ligne trouvée, une zone rendue est vidée : elle ne garde jamais une ancienne valeur.
- Une fonction inconnue rend `12`, sans toucher à la base.
- `DASOCCNX` refuse une base qui n'a pas le nom demandé, pas la bonne version, ou qui convertit les caractères. Il ferme alors la connexion. Le mot de passe est effacé de la mémoire après usage.
- Les variables hôtes sont en `LOCAL-STORAGE` : elles repartent de zéro à chaque appel.
- Retenir la journée se fait par `WITH RS USE AND KEEP SHARE LOCKS`, la verrouiller par `LOCK TABLE … IN EXCLUSIVE MODE` : avant la première ouverture, il n'y a pas de ligne à verrouiller, et deux actions sensibles doivent quand même s'attendre. Le verrou dure jusqu'à la validation ou l'annulation.

## 7. Déroulement

### `PGSOCFER`, fermeture

| Étape | Action | Si elle échoue |
| --- | --- | --- |
| 1 | Se connecter, vérifier la version de la base | 12, sans trace possible |
| 2 | Écrire le début du passage, **valider** | 12 |
| 3 | Lire la date à fermer dans `SOCPRM` | 12 |
| 4 | Verrouiller la journée ouverte | 12 après 30 secondes |
| 5 | Date déjà fermée : écrire la fin, code 0 | — |
| 6 | Date différente de la journée ouverte : refuser | 12 |
| 7 | Chercher les traitements attendus qui manquent ou qui tournent encore, les nommer. Vérifier que le dernier envoi `JOURNEE` est écrit | 12 |
| 8 | Chercher le jour ouvrable suivant | 12 |
| 9 | Inscrire la fermeture, avancer la date, réserver le numéro d'envoi de `JOURNEE`, écrire la fin (0, ou 4 si le calendrier est trop court), **valider** | 12, tout est annulé |

Après une annulation, la fin du passage est écrite dans une transaction à part, avec le code 12. Si cela échoue aussi, le début reste sans fin : c'est un échec, comme le veut SOC-RG-19.

L'étape 4 précède l'étape 7. Un traitement qui a noté son début avant l'étape 4 est vu à l'étape 7. Un traitement qui démarre après attend la fin de la fermeture, puis reçoit la nouvelle date.

Précisions fixées à l'étape 6 de la construction :

- Tous les traitements qui manquent sont nommés, avec leur raison : `ABSENT`, `SANS FIN`, le code rendu, ou `A REFAIRE`.
- La durée minimale du calendrier est celle en vigueur le jour qui s'ouvre. Sans valeur, la fermeture est refusée.
- `PGSOCFER` ne peut pas être déclaré traitement attendu : il se verrait lui-même « sans fin », et la journée ne fermerait jamais. `SPSOCSEN` le refuse, motif 58. L'enlever reste permis.
- Les motifs 90 à 98 viennent de `SPSOCCLO`. S'y ajoutent 66, `SOCPRM` absent, incomplet ou avec autre chose que la date ; 67, aucune valeur de `CAL-JOURS-MINI` ; 39, plus de numéro d'envoi. Le motif est dans le compte rendu du programme ; la base garde le passage et son code 12.

### `PGSOCACT`, action sensible

| Étape | Demande | Validation |
| --- | --- | --- |
| 1 | Début du passage, **valider** | Identique |
| 2 | Contrôler tout le fichier : contrat, fin, numéro, empreinte. Déjà pris et identique : 0 | Identique |
| 3 | Verrouiller la journée ouverte, si elle existe | Identique |
| 4 | Clé déjà connue : même contenu, rendre la référence ; autre contenu, refuser | Identique |
| 5 | Contrôler les règles de l'action | Contrôler à nouveau les mêmes règles, et que le valideur est une autre personne |
| 6 | Donner une référence, enregistrer la demande et son détail | Enregistrer la validation, **appliquer** l'action |
| 7 | Enregistrer l'envoi reçu et la fin, **valider** | De plus, réserver un numéro d'envoi `CALENDRIER` (action `CAL`) ou `JOURNEE` (action `OUV`), si le précédent est écrit |

Un refus annule tout, puis inscrit le motif dans `TBSOCREJ` et la fin avec le code 12.

Pour une action `CAL`, le calendrier **entier** est contrôlé après la modification et avant la validation. La première ouverture (`OUV`) demande un calendrier qui contient déjà le jour ouvrable précédent, et une valeur en vigueur pour `CAL-JOURS-MINI`. L'installation se fait donc dans l'ordre : calendrier, paramètre, traitements attendus, ouverture.

Précisions fixées à l'étape 5 de la construction :

- Un trou est refusé **dès la demande** : la modification du calendrier est faite, contrôlée, puis défaite par le repère de `DASOCCNX`. Le contrôle est refait à la validation, car une autre action a pu passer entre les deux.
- Un écart avec les jours de T2 est affiché avec sa date, et donne le code 4 à la demande comme à la validation. Un calendrier plus court que `CAL-JOURS-MINI` donne aussi 4 à l'ouverture.
- Une demande qui n'émet rien n'attend pas l'écriture de l'envoi précédent. Seule la validation de `CAL` ou `OUV` attend (C-13).
- Valeur d'un paramètre : on n'en ajoute pas une seconde le même jour. Pour remplacer une valeur future, une seule action l'annule puis en ajoute une autre, dans cet ordre.
- Périodes d'un traitement attendu : elles se suivent sans se recouvrir. Une période finie avant la journée ouverte ne change plus. Une fin encore à venir peut être repoussée.
- Une action a 5 000 détails au plus. Deux détails de même sens, même objet et même date sont refusés.
- La référence n'est affichée qu'après la validation dans la base. Si la réponse de la base est perdue, le code est 12, et la relance du même fichier redonne la référence.
- Une erreur de la base n'inscrit pas de motif dans `TBSOCREJ` : ce n'est pas un refus. Elle donne la fin avec le code 12, et le code SQL est affiché.

Motifs propres à ce programme, en plus de ceux des sous-programmes :

| Motif | Raison | Motif | Raison |
| --- | --- | --- | --- |
| 17 | Fichier absent ou illisible | 27 | Calendrier avec un trou |
| 18 | Aucune action | 28 | Envoi précédent pas encore écrit |
| 19 | Enregistrement inattendu | 29 | Paramètre inconnu |
| 20 | Nombre de détails faux | 30 | Une valeur existe déjà à cette date |
| 21 | Référence fausse ou inconnue | 35 | Aucune valeur à cette date |
| 22 | Un envoi manque | 36 | Période impossible |
| 23 | Même numéro, autre contenu | 37 | Jour ouvrable précédent inconnu |
| 24 | Clé déjà prise par une autre action | 38 | Jour ouvrable suivant inconnu |
| 25 | Demande déjà validée | 39 | Plus de numéro d'envoi |
| 26 | Détail en double | | |

### `PGSOCEMI`, écriture des fichiers

Il retient la journée ouverte en partage, lit le dernier numéro d'envoi de chaque contrat et réécrit le fichier depuis la base. Il note ensuite l'envoi dans `TBSOCECR`, s'il n'y est pas déjà. Un contrat sans envoi ne produit pas de fichier. L'en-tête ne contient aucune heure : le fichier est identique à chaque relance.

Le programme écrit sous un nom provisoire. Le script de lancement ne donne le nom définitif que si le code retour est 0 ou 4. Sur z/OS, le JCL passe par des fichiers temporaires (section 8, « JCL »). Si le changement de nom échoue, le script rend 12 et la chaîne s'arrête : on relance `PGSOCEMI`.

Précisions fixées à l'étape 6 de la construction :

- Ce script est `tools/journee.py`. `fermer` lance `PGSOCFER` puis `PGSOCEMI`, `emettre` lance `PGSOCEMI` seul. `CALENDRIER` paraît avant `JOURNEE` : quand la nouvelle journée est annoncée, son calendrier est déjà là.
- La date de l'en-tête est celle de l'envoi, pas celle du passage.
- **Un même numéro garde toujours le même contenu.** `JOURNEE` porte le jour ouvrable suivant : si une action sur le calendrier le change, `PGSOCACT` réserve aussi un nouvel envoi `JOURNEE`. Il faut donc que le précédent soit écrit (motif 28).
- Avant la première ouverture, il n'y a pas de ligne à retenir. La lecture garde quand même un verrou d'intention sur la table : une action sensible, qui la verrouille en entier, attend. Un test le vérifie.
- Motifs : 62, un fichier ne peut pas être écrit, avec son code `FILE STATUS` ; 37, jour ouvrable précédent inconnu.

## 8. Fichiers

Enregistrements de longueur fixe, sans séparateur, comme dans `VirementSepa`. Une date s'écrit `AAAAMMJJ`. Une zone de réserve est à espaces, et n'est jamais contrôlée à la lecture (SOC-RG-16).

### Enveloppe, commune à tous les contrats

| En-tête | Position | Format |
| --- | --- | --- |
| Type, `0` | 1 | `X(1)` |
| Contrat | 2 à 11 | `X(10)` |
| Version, `01.00` | 12 à 16 | `X(5)` |
| Émetteur | 17 à 19 | `X(3)` |
| Date comptable, `00010101` avant la première ouverture | 20 à 27 | `9(8)` |
| Numéro d'envoi | 28 à 36 | `9(9)` |
| Réserve | 37 à la fin | |

| Fin | Position | Format |
| --- | --- | --- |
| Type, `9` | 1 | `X(1)` |
| Nombre d'enregistrements, sans l'en-tête ni la fin | 2 à 10 | `9(9)` |
| Total des montants, signe en tête | 11 à 28 | `S9(15)V99 SIGN LEADING SEPARATE` |
| Réserve | 29 à la fin | |

### `JOURNEE` 1.0, 80 caractères, un enregistrement

| Zone | Position | Format |
| --- | --- | --- |
| Type, `1` | 1 | `X(1)` |
| Date comptable ouverte | 2 à 9 | `9(8)` |
| Jour ouvrable précédent | 10 à 17 | `9(8)` |
| Jour ouvrable suivant, `00000000` si le calendrier n'en a pas encore | 18 à 25 | `9(8)` |
| Réserve | 26 à 80 | |

### `CALENDRIER` 1.0, 80 caractères, un enregistrement par jour

| Zone | Position | Format |
| --- | --- | --- |
| Type, `1` | 1 | `X(1)` |
| Date | 2 à 9 | `9(8)` |
| Ouvrable, `O` ou `N` | 10 | `X(1)` |
| Réserve | 11 à 80 | |

### `DEMANDE` 1.0, 120 caractères

Un enregistrement d'action, puis ses détails. Une validation n'a pas de détail.

| Action | Position | Format |
| --- | --- | --- |
| Type, `1` | 1 | `X(1)` |
| Sens : `D` demande, `V` validation | 2 | `X(1)` |
| Type d'action : `CAL`, `PAR`, `ATT`, `OUV` | 3 à 5 | `X(3)` |
| Agent | 6 à 11 | `X(6)` |
| Clé de demande | 12 à 46 | `X(35)` |
| Référence validée, à espaces pour une demande | 47 à 67 | `X(21)` |
| Réserve | 68 à 120 | |

| Détail | Position | Format |
| --- | --- | --- |
| Type, `2` | 1 | `X(1)` |
| Sens : `A` ajouter, `X` annuler | 2 | `X(1)` |
| Objet : paramètre ou traitement | 3 à 18 | `X(16)` |
| Date d'effet, ou jour du calendrier | 19 à 26 | `9(8)` |
| Valeur | 27 à 76 | `X(50)` |
| Réserve | 77 à 120 | |

### `SOCCNX`, 80 caractères, un enregistrement

Nom de la base en 1 à 8, compte en 9 à 16, mot de passe en 17 à 80. Compte à espaces : celui de la session. Sans ce fichier, ou sans nom de base, le programme s'arrête avec 12 (C-11). Le mot de passe n'est jamais affiché, et il est effacé de la mémoire après usage. Ce fichier se protège comme un mot de passe : lisible par le seul compte qui lance les traitements, et jamais dans le dépôt.

### `SOCPRM`, 80 caractères, un enregistrement

Date à fermer en 1 à 8, réserve ensuite. Le lancement la recopie du dernier fichier `JOURNEE` reçu, jamais de l'horloge. Une relance garde la même.

Un seul enregistrement, et rien après la date : ce fichier est écrit par notre lancement, un caractère de trop est donc une erreur (motif 66).

### JCL

Trois travaux dans `jcl/`, **non exécutés** : aucun z/OS n'est disponible.

| Travail | Rôle | Quand |
| --- | --- | --- |
| `SOCJ0090` | Recopie la date du dernier `JOURNEE` dans `SOCPRM` | Une fois par jour, avant `SOCJ0100` |
| `SOCJ0100` | `PGSOCFER`, puis `PGSOCEMI`, puis parution des deux fichiers | Chaque jour ouvrable |
| `SOCJ0200` | `PGSOCACT`, puis `PGSOCEMI`, puis parution | À chaque action sensible |

- **Un fichier incomplet ne doit jamais paraître.** La conception disait que `DISP=(NEW,CATLG,DELETE)` y suffisait : c'était faux. Le troisième paramètre ne vaut que si l'étape finit en [ABEND](https://www.ibm.com/docs/en/SSLTBW_2.1.0/com.ibm.zos.v2r1.ieab600/xdddisp.htm). Un programme qui rend 12 finit normalement : son fichier serait catalogué. Les programmes écrivent donc dans des fichiers temporaires. Une copie les fait paraître seulement si le code est 0 ou 4, avec [`PARM='ABEND'`](https://www.ibm.com/support/knowledgecenter/SSLTBW_2.2.0/com.ibm.zos.v2r2.icea100/spexec.htm) : si elle échoue, son fichier est supprimé.
- `CALENDRIER` paraît avant `JOURNEE`, comme avec `tools/journee.py`.
- Reprise : relancer `SOCJ0100` ou `SOCJ0200` en entier. `SOCJ0090` n'est pas repassé : la date à fermer reste la même.
- `tools/jcl.py` compare les JCL aux programmes : fichiers présents, longueurs, conditions entre étapes, parution par une copie seulement. `tests/python/test_jcl.py` vérifie qu'il voit chaque écart. Il ne remplace pas une exécution.

À vérifier ou à adapter en phase 8, sur un vrai z/OS :

- le code rendu par `IKJEFT1B` quand le programme rend 4 ou 12 : la documentation d'IBM n'a pas pu être lue sur ce point ;
- `DASOCCNX` contrôle trois caractères témoins en ISO 8859-15 : en EBCDIC, il refuserait la connexion ;
- `CONNECT` avec compte et mot de passe, `BIND` des modules et plan `SOCPLAN` ;
- les noms de bibliothèques, de sous-système et de classe, qui sont des exemples ;
- la lecture de `SOCPRM(0)` et la création de `(+1)` dans deux travaux qui se suivent.

## 9. Règles, composants et tests

Chaque règle a trois exemples dans la spécification. Ils sont testés en Gherkin quand la règle se vérifie sans base, sinon en Python avec Db2. La colonne « En plus » liste les tests qui s'y ajoutent.

| Règle | Composants | Barrière de la base | En plus |
| --- | --- | --- | --- |
| RG-01 | `SPSOCCLO`, `DASOCJOU` | Table d'une ligne | Ajout direct d'une deuxième ligne |
| RG-02 | `SPSOCCLO`, `DASOCCAL` | `COU` 75003 | Sauter un jour, reculer, jour non ouvrable |
| RG-03 | `SPSOCCLO`, `PGSOCFER`, `PGSOCEMI` | Clé de `JOU` | Dix relances de suite, fichier identique octet par octet |
| RG-04 | `PGSOCFER`, `DASOCCNX` | Transaction | Panne provoquée après chaque ordre de l'étape 9 |
| RG-05 | `DASOCPAS`, `DASOCATT`, `SPSOCCLO` | `ATT` 75002 | Passage en cours, passage sans fin, traitement qui démarre pendant la fermeture |
| RG-06 | `DASOCJOU` | Verrou de `COU` | Opération et fermeture en même temps |
| RG-07 | `SPSOCDAT`, `SPSOCFET`, `PGSOCACT` | `CAL` 75002 | Propriété : comparaison avec le calcul de `VirementSepa` de 2001 à 2100 |
| RG-08 | `SPSOCCLO`, `DASOCPAR` | — | 399, 400 et 401 jours |
| RG-09 | `SPSOCSEN` | `CAL` 75002 | Date dépassée entre demande et validation |
| RG-10 | `DASOCPAR` | Clé de `VAL` | Propriété : une seule valeur à toute date |
| RG-11 | `SPSOCSEN` | `VAL` 75002 | Annulation tracée |
| RG-12 | `SPSOCTYP` | — | Chaque type à ses deux bornes |
| RG-13 | `DASOCREF` | Clé et borne de `CPT` | Deux demandes en même temps ; dernier numéro |
| RG-14 | `PGSOCACT`, `DASOCACT` | `ACT`, `DEC` uniques | Un seul caractère de différence |
| RG-15 | `SPSOCCTR` | — | Fichier vide, coupé à chaque enregistrement, données après la fin |
| RG-16 | `SPSOCCTR` | — | Réserve non vide |
| RG-17 | `DASOCENV`, `PGSOCEMI` | Clés de `ENV` et de `ECR` | Même numéro, un caractère différent. Fermer sans avoir écrit l'envoi précédent : refus |
| RG-18 | `SPSOCSEN`, `DASOCACT` | `DEC` | Validation directe par la même personne |
| RG-19 | `DASOCPAS`, tous les `PG` | — | Processus tué en plein travail |
| RG-20 | Droits | 75001 | Modifier et effacer chaque table de trace, avec les deux comptes |
| RG-21 | `SPSOCMNT` | `DECIMAL(15,2)` | Propriété : somme comparée à un calcul exact en Python |
| RG-22 | `SPSOCMNT` | — | Propriété : arrondi comparé à Python, positifs et négatifs |

Pannes de la section 8 de la spécification, et leurs tests :

| Panne | Fichier | Test |
| --- | --- | --- |
| Relance du même jour | `test_pgsocfer.py` | `test_dix_relances` |
| Arrêt en cours de traitement | `test_pgsocfer.py`, `test_pgsocact.py` | `test_fermeture_tuee`, `test_arret_brutal_d_un_programme`, `test_programme_tue` |
| Deux fermetures en même temps | `test_pgsocfer.py`, `test_simultaneite.py` | `test_deux_fermetures_en_meme_temps`, `test_verrou_trop_long` |
| Fichier absent, vide ou tronqué | `test_pgsocact.py`, `test_pgsocfer.py` | `test_fichier_absent_ou_vide`, `test_fichiers_refuses`, `test_date_a_fermer_refusee` |
| Fichier `JOURNEE` perdu | `test_soixante_journees.py` | Fin de `test_soixante_journees` |
| Base arrêtée ou connexion coupée | `test_pgsocfer.py`, `test_simultaneite.py` | `test_base_inaccessible`, `test_connexion_coupee_par_db2` |
| Verrou ou interblocage | `test_simultaneite.py` | `test_verrou_trop_long` ; Db2 rend le même code, -911, dans les deux cas |
| Disque plein | `test_pgsocfer.py` | `test_disque_plein`, sous Linux ; `test_sortie_impossible` partout |
| Autre structure de la base | `test_simultaneite.py` | `test_autre_version_de_la_base` |

Une fermeture et une action sensible en même temps : trois tests de `test_simultaneite.py`, selon celle qui passe en premier et selon que le jour suivant change ou non.

Pour provoquer une panne à un endroit précis, les tests remplacent un module `DA` par un module de même nom qui échoue au moment voulu. Aucun code de test n'entre dans les programmes livrés.

Test de durée : 60 journées de suite, une première fois autour des fêtes de fin d'année, une autre autour de Pâques.

## 10. Rangement et ordre de construction

```
src/cobol   SPSOCxxx.cbl        sql/        scripts numérotés
src/base    DASOCxxx.sqb        specs/      scénarios et liste des règles
src/batch   PGSOCxxx.cbl        tests/      cobol et python
src/copy    CPSOCxxx.cpy        jcl/  tools/
```

Chaque ligne est une PR, avec ses tests écrits d'abord.

| Ordre | Contenu | Ce que cela prouve |
| --- | --- | --- |
| 1 | Rangement, contrôles automatiques, CI, `SPSOCDAT` et `SPSOCFET` | Double compilation sans avertissement |
| 2 | Les cinq autres sous-programmes de règles | Les règles, sans base |
| 3 | Scripts de la base, déclencheurs, droits | Les barrières. Essai de Db2 et GnuCOBOL dans la CI |
| 4 | Modules `DA` | L'accès à la base |
| 5 | `PGSOCACT` | Deux personnes, installation |
| 6 | `PGSOCFER` et `PGSOCEMI` | **Le programme témoin passe toute la chaîne** |
| 7 | Pannes, simultanéité, 60 journées, JCL | Les critères d'acceptation |

L'essai de GnuCOBOL avec Db2 a réussi le 24/12/2026 (section 11). La CI lance les mêmes essais avec `tests/db2/lancer.sh`, sur quatre machines. Dans un même conteneur, les séries passent l'une après l'autre : lancées à sept en même temps, trois tests de simultanéité et la limite de durée des 60 journées ont échoué ; l'une après l'autre, tout passe. Ainsi, la voie de repli de la spécification ne sert pas.

## 11. Ce qui est prouvé, ce qui ne l'est pas

Essais du 23/12/2026 sur Db2 12.1.4, dans une base jetable supprimée ensuite, avec une partie des tables :

| Point | Résultat |
| --- | --- |
| Deuxième journée ouverte | Refusée, par la clé (−803) et par la contrainte (−545) |
| Sauter le 24/12, choisir le 25/12, effacer la journée ouverte | Refusés (75003) |
| Passer du 24/12 au 28/12 | Accepté |
| Modifier ou effacer un début de passage, même par le propriétaire | Refusé (75001) |
| Modifier un jour déjà atteint | Refusé (75002) |
| Valider sa propre demande, ou mentir sur le demandeur | Refusé (−545, −530) |
| `SOCEXE` ajoute une trace par le module | Accepté |
| `SOCEXE` ajoute ou efface directement, ou retire un déclencheur | Refusé (−551) |
| Fermer pendant qu'une opération retient la date | Attente, puis annulation propre (−911) |
| Deux fermetures en même temps | La seconde attend, puis ne trouve plus rien à fermer (+100) |
| Arrondi depuis 23 chiffres : maximum, négatif, demi-centime, dépassement | Cinq cas justes, identiques avec GnuCOBOL strict et Visual COBOL |
| Empreinte SHA-256 | `HASH(…, 2)` fonctionne. `HASH_SHA256` n'existe pas dans cette version |

Étape 3, 24/12/2026 : les 17 tables, les 33 déclencheurs, les droits de `SOCEXE` et l'absence de droit pour `PUBLIC` sont vérifiés par `tests/python/test_base.py`, dans une base jetable. Chaque barrière a aussi été retirée ou affaiblie, une à une, pour vérifier que les tests s'en aperçoivent.

Étape 4, 24/12/2026 : les neuf modules `DA` passent les 51 tests de `tests/python/test_acces.py` avec Visual COBOL sur le poste, puis avec GnuCOBOL 3.1.2 dans un conteneur, sous le compte `SOCEXE`. Deux cas sont maintenant prouvés : une opération et une fermeture en même temps (C-02), et un traitement qui démarre pendant la fermeture (C-12). 41 erreurs ont été mises une à une dans les modules : les tests les voient toutes.

Étape 5, 24/12/2026 : `PGSOCACT` passe les 29 tests de `tests/python/test_pgsocact.py` avec Visual COBOL sur le poste, puis avec GnuCOBOL 3.1.2 dans un conteneur, sous le compte `SOCEXE` et son mot de passe. L'installation complète est jouée : calendrier de 4 000 jours, paramètre, traitements attendus, première ouverture.

- **Pannes** : la base échoue à chaque appel du programme, l'un après l'autre, pour les quatre types d'action. D'une suite d'appels de la même fonction, les trois premiers sont essayés. Chaque fois : code 12, et rien n'a changé.
- **Coupure** : connexion perdue, programme tué juste avant la validation, réponse de la base perdue. La relance donne le bon résultat, une seule fois.
- **En même temps** : le même fichier deux fois, y compris avant la première ouverture, et deux valideurs pour une demande.
- **C-13** : la validation est refusée tant que l'envoi précédent n'est pas noté écrit.
- 63 erreurs ont été mises une à une dans le programme. Neuf n'étaient pas vues : des tests ont été ajoutés, et toutes le sont maintenant. Une 64e ne changeait aucun résultat : le contrôle en double a été retiré.

Étape 6, 24/12/2026 : `PGSOCFER`, `PGSOCEMI` et le lanceur `tools/journee.py` passent les tests de `tests/python/test_pgsocfer.py` avec Visual COBOL sur le poste, puis avec GnuCOBOL 3.1.2 dans un conteneur, sous le compte `SOCEXE`. Le programme témoin passe donc toute la chaîne : `PGSOCACT` installe la banque, puis les journées du 23/12/2026 au 04/01/2027 ferment et leurs fichiers paraissent. Chaque fichier est comparé octet par octet à un fichier calculé par le test.

- **Relances** : dix de suite, fichiers identiques, date inchangée. Arrêt après la validation, avant le fichier : la relance l'écrit.
- **Pannes** : la base échoue à chaque appel des deux programmes, l'un après l'autre. Fermeture tuée avant la validation, réponse perdue, sortie impossible, validation refusée après l'écriture, programme arrêté brutalement : code 12, et l'ancien fichier reste seul visible.
- **Disque plein** : essayé sous Linux seulement, avec `/dev/full`.
- **En même temps** : deux fermetures, l'une ferme (0 ou 4), l'autre attend et rend 0. Une fermeture attend la fin de `PGSOCEMI`.
- **C-13** est maintenant prouvé avec le vrai `PGSOCEMI`.
- 55 erreurs ont été mises une à une dans les programmes et le lanceur. Les tests en voient 54 ; plusieurs ont été ajoutés pour cela. La dernière portait sur un verrou inutile, qui a été retiré.

Étape 7, 24/12/2026 : la chaîne entière passe `tests/python/test_soixante_journees.py` et `tests/python/test_simultaneite.py`, avec Visual COBOL sur le poste et avec GnuCOBOL 3.1.2 dans un conteneur, sous le compte `SOCEXE`.

- **60 journées de suite**, deux fois : du 30/11/2026, fêtes de fin d'année, et du 14/02/2028, avec le 29 février, Pâques et le 1er mai. La date à fermer est lue dans le dernier fichier `JOURNEE`, le calendrier a 4 000 jours, chaque fichier est comparé octet par octet. Sur le poste : 34 secondes pour 60 journées, 1 seconde au plus pour une fermeture. Les objectifs de la spécification sont 5 minutes et 10 secondes.
- **Fermeture et action en même temps** : celle qui arrive en second attend, puis travaille sur l'état laissé par la première.
- **Pannes** : verrou trop long, connexion coupée par Db2 juste avant la validation, base plus ancienne ou plus récente que les programmes.
- 10 erreurs ont été mises une à une dans les verrous, la version, les envois et les traces : les tests les voient toutes, neuf par les nouveaux et une par `test_pgsocfer.py`.
- **JCL** : leur accord avec les programmes est contrôlé, leur exécution n'est pas essayée.

Une instance Db2 toute neuve ne doit pas recevoir ses premières bases en même temps : dans le conteneur, cinq créations simultanées ont abîmé la liste des bases (SQL10004C). Créées l'une après l'autre, elles fonctionnent.

GnuCOBOL a montré un défaut que Visual COBOL laissait passer : trois modules copiaient un nombre vide. Il est corrigé, et l'option `CHECKNUM` de Visual COBOL fait maintenant le même contrôle sur le poste.

Essai de GnuCOBOL avec Db2, 24/12/2026. Db2 12.1.4 dans un conteneur, GnuCOBOL 3.1.2 dans un autre, base créée par `tools/base.py`, connexion de `SOCEXE` par le réseau avec son mot de passe.

| Cas | Résultat |
| --- | --- |
| Ajout par un module, sans droit direct sur la table | Accepté |
| Clé en double, ligne absente, date fausse, `NULL` sans indicateur | -803, 100, -181, -305 |
| Effacement d'une trace par le module | Refusé par le déclencheur : 75001 |
| SQL direct de `SOCEXE` : effacer, modifier, retirer un déclencheur | Refusé : -551 |
| 9999999999999.99 et -0.01, aller et retour ; un centime de trop | Exacts ; -413 |
| Accents et signe euro en ISO 8859-15 (`DB2CODEPAGE=923`) | Octets identiques |
| Curseur, annulation, mauvais mot de passe | Conformes ; -30082 |

Ce qu'il faut pour que cela marche :

- précompiler avec `TARGET IBMCOB` et compiler avec les copies `include/cobol_a`. La cible `MFCOB`, celle de Visual COBOL, demande une fonction de Micro Focus que GnuCOBOL n'a pas. Le même source `.sqb` est donc précompilé une fois par compilateur, chacun avec son module dans la base ;
- lier avec `-Wl,--no-as-needed -ldb2`, sinon la bibliothèque Db2 est écartée ;
- ne pas définir `DB2PATH` sous Linux : cette variable de Windows bloque la commande `db2` sans message ;
- écrire `CHARSET(ASCII)` pour Visual COBOL : le dialecte Enterprise COBOL travaille sinon en EBCDIC, et les modules qui portent le code de Db2 en ASCII. Ces modules sont compilés sans ce dialecte (D-13) ;
- côté client, une instance Db2 avec ses dossiers `lib64`, `msg`, `conv` et `security64`, et un fichier `db2dsdriver.cfg` qui nomme la base et son adresse.

IBM ne cite pas GnuCOBOL parmi les compilateurs pris en charge : à chaque nouvelle version de Db2 ou de GnuCOBOL, ces cas sont à rejouer.

### Mise à jour du 25/12/2026, version 5 de la base

Vérifié sur le poste, avec Visual COBOL et Db2 12.1.4. GnuCOBOL avec Db2 est vérifié par la CI.

- **Reprise** : une base 0.1.0 remplie reçoit `SOC005-perimetres.sql` sans qu'aucune ligne change (`test_mise_a_jour_d_une_base_0_1_0`). L'empreinte des quatre scripts livrés est contrôlée : un script livré ne peut plus changer.
- **À refaire** : le dernier passage réussi du jour est marqué, une seule fois, même si une relance a échoué depuis. Une fermeture lancée au même moment attend.
- **Autre périmètre** : un script `REF` passe après ceux du socle, et un module `DAREF` est lié au schéma `REF`.
- 20 erreurs ont été mises une à une dans le script, les modules, `PGSOCFER` et les outils : les tests les voient toutes.

Reste à prouver pendant la construction :

- une erreur vue seulement à la clôture d'un fichier : `PGSOCEMI` la contrôle, mais aucun essai ne la provoque, car ici l'écriture échoue avant ;
- le motif 39, plus de numéro d'envoi : il faudrait 999 999 999 envois, aucun test ne le provoque ;
- les trois JCL, jamais exécutés (section 8) ;
- le SQL sur un vrai z/OS, en phase 8. IBM documente la [fonction `HASH`](https://www.ibm.com/docs/SSEPEK_12.0.0/sqlref/src/tpc/db2z_bif_hash.html) pour Db2 z/OS, mais nous ne l'y avons pas essayée.
