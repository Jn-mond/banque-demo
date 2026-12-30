# Conception — Référentiel clients et comptes (`REF`), lot 1

- Statut : **validée le 25/12/2026**, avec la limite sur les décès enregistrés par erreur (section 12)
- Du 24/12/2026, pour la [spécification](../specs/REF_LOT1.md) 1.0
- S'appuie sur la [conception du socle](SOC_LOT1.md) : ce qui y est fixé n'est pas répété
- Ce document ne contient pas de code. Il fixe les tables, les programmes, les fichiers et les tests

## 1. Vue d'ensemble

```
 REFDEMANDE ──► PGREFDEM ──► base Db2, schéma REF ──► PGREFRET ──► REFRETOUR
                                   │      ▲
                    chaque soir    │      └── PGREFSUI (échéances, retards)
                                   ├────────► PGREFCOM ──► COMPTES ──► PGSOCFER (socle)
                                   │
 autres périmètres ──► SPREFUSA, SPREFNOM (réponses dans la journée)
```

| Programme | Rôle | Quand |
| --- | --- | --- |
| `PGREFDEM` | Prend un fichier de demandes et de validations, et les traite une par une | À chaque fichier |
| `PGREFRET` | Écrit la réponse à ce fichier, à partir de la base | Après `PGREFDEM` |
| `PGREFSUI` | Termine les mandats arrivés à échéance, signale les clôtures en retard | Chaque soir, traitement attendu |
| `PGREFCOM` | Écrit les comptes en fin de journée | Chaque soir après `PGREFSUI`, traitement attendu |

| Service | Réponse | Règle |
| --- | --- | --- |
| `SPREFUSA` | Ce compte peut-il être débité ou crédité ? | RG-26 |
| `SPREFNOM` | Quels noms désignent ses titulaires ? | RG-28 |
| `SPCGESOL` | Le solde est-il nul, sans rien en attente ? Rendu par `CGE`, **simulé** jusqu'à la phase 2 | RG-24 |

## 2. Décisions de conception

| N° | Décision | Pourquoi |
| --- | --- | --- |
| R-01 | Rien n'est écrasé : identité, adresse, forme et état d'un compte sont des **historiques** où l'on ajoute une ligne. Une période reçoit sa fin une seule fois | L'état à n'importe quelle date se relit. Un fichier `COMPTES` perdu se refait à l'identique |
| R-02 | Une demande est traitée **seule**, dans sa propre transaction | Une demande fausse n'arrête pas les suivantes. Un arrêt laisse chaque demande faite ou pas faite |
| R-03 | Une seule demande modifie `REF` à la fois, grâce à un verrou commun | Deux créations simultanées de la même personne, ou deux ouvertures, se suivent. 500 demandes par jour ne justifient pas plus de complexité |
| R-04 | Le service `SPREFUSA` retient le compte **en partage** jusqu'à la fin de la transaction de l'appelant. Poser un blocage le retient en exclusif | Un compte ne peut pas être bloqué ou clos entre la réponse et l'écriture qui s'en sert |
| R-05 | Le résultat de chaque ligne du fichier est enregistré dans la même transaction que son effet | La reprise saute les lignes déjà traitées, et `REFRETOUR` se refait à partir de la base |
| R-06 | Une clé sert une seule fois par agent, pour une demande ou une validation, même rejetée | Rejouer donne toujours la même réponse. Une demande corrigée est une nouvelle demande, avec une nouvelle clé |
| R-07 | Le fichier suivant n'est pris que si le précédent est terminé et sa réponse écrite | Même raison que C-13 au socle |
| R-08 | `REFDEMANDE` a des lignes « rubrique, valeur » de 120 caractères | 22 types de demande avec un seul dessin. Le contrôle d'enveloppe et l'empreinte du socle servent sans changement |
| R-09 | Le contenu d'une demande est gardé à part de sa trace. Une demande rejetée ne garde que son empreinte | La trace ne contient aucune donnée personnelle (RG-31), et une personne refusée ne laisse pas ses données |
| R-10 | Un code motif a quatre chiffres : le numéro de la règle, puis un ordre. `0801` est le premier motif de REF-RG-08 | Le motif cite sa règle, comme la spécification le demande |
| R-11 | Un changement fait après l'écriture de `COMPTES` rend ce passage **à refaire** : la journée ne ferme pas | Sinon le fichier du soir serait faux. Refuser les demandes le soir empêcherait de poser un blocage urgent |
| R-12 | Les scripts de la base ont une seule numérotation, tous périmètres confondus | Une base a une seule version. `DASOCCNX` la contrôle déjà |
| R-13 | `SOCEXE` reste le seul compte d'exécution | Une transaction touche `REF` et `SOC` ensemble. Limite : un programme d'un autre périmètre pourrait appeler un module d'écriture de `REF`. Un test des appels l'interdit |

**Ordre des verrous**, le même partout, pour que deux traitements ne s'attendent jamais l'un l'autre : la journée, puis `REF`, puis les compteurs, puis les comptes par numéro croissant. Les périmètres suivants devront le respecter.

## 3. Noms

La norme du socle s'applique : type, `REF`, objet. Le préfixe des données d'une copie `CPREFxxx` est `Rxxx-`. Le service demandé à `CGE` porte déjà son nom définitif : `SPCGESOL`, copie `CPCGESOL`, préfixe `CSOL-`.

| Sorte | Noms |
| --- | --- |
| Programmes | `PGREFDEM`, `PGREFRET`, `PGREFSUI`, `PGREFCOM` |
| Règles | `SPREFIDE`, `SPREFSIR`, `SPREFAGE`, `SPREFJUS`, `SPREFCLE`, `SPREFTYP`, `SPREFIBA`, `SPREFQUA`, `SPREFOUV`, `SPREFMAN`, `SPREFETA`, `SPREFDEL`, `SPREFRUB`, `SPREFACT` |
| Traitement d'une demande | `SPREFTPE`, `SPREFTOU`, `SPREFTVI`, `SPREFTDC`, `SPREFTCL` |
| Services | `SPREFUSA`, `SPREFNOM` |
| Accès aux données | `DAREFNUM`, `DAREFPER`, `DAREFLIE`, `DAREFCPT`, `DAREFMDT`, `DAREFBLO`, `DAREFCLO`, `DAREFREN`, `DAREFDCL`, `DAREFDEM`, `DAREFLOT`, `DAREFCOM` |
| Copies de fichier | `CPREFEDE` (`REFDEMANDE`), `CPREFERE` (`REFRETOUR`), `CPREFECO` (`COMPTES`) |

## 4. Tables

Schéma `REF`. Toutes les colonnes sont obligatoires, sauf mention « facultatif ». `_REF CHAR(21)` est la référence de la demande qui a créé la ligne ; elle existe toujours dans `TBREFAPP`. `_RANG INTEGER` compte à partir de 1.

**Dates.** `_EFFET` et `_DEBUT` : premier jour où la ligne vaut. `_FIN` : premier jour où elle ne vaut **plus**. Seul `MAN_TERME` est inclus, comme le veut RG-18.

### Personnes

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBREFPER` personne | `PER_NUM CHAR(10)` clé, `PER_GENRE CHAR(1)`, `PER_DATE DATE`, `PER_REF` | `P` et 9 chiffres. Genre `P` physique ou `S` société |
| `TBREFIDP` identité physique | `IDP_PER`, `IDP_RANG`, clé sur les deux, `IDP_NOM VARCHAR(70)`, `IDP_PRENOMS VARCHAR(70)`, `IDP_NAISSANCE DATE`, `IDP_COMMUNE VARCHAR(70)`, `IDP_PAYS CHAR(2)`, `IDP_SIREN CHAR(9)` facultatif, `IDP_NATURE CHAR(1)`, `IDP_MOTIF VARCHAR(70)` facultatif, `IDP_EFFET DATE`, `IDP_REF` | La personne est physique. Nature `C` création, `M` modification, `X` correction ; une correction a un motif |
| `TBREFIDS` identité de société | `IDS_PER`, `IDS_RANG`, clé sur les deux, `IDS_DENOMINATION VARCHAR(70)`, `IDS_FORME VARCHAR(35)`, `IDS_SIREN CHAR(9)`, `IDS_NATURE`, `IDS_MOTIF` facultatif, `IDS_EFFET`, `IDS_REF` | La personne est une société. Même contrôle de nature |
| `TBREFADR` adresse | `ADR_PER`, `ADR_RANG`, clé sur les deux, `ADR_NUMERO VARCHAR(16)`, `ADR_RUE VARCHAR(70)`, `ADR_POSTAL VARCHAR(16)`, facultatifs, `ADR_VILLE VARCHAR(35)`, `ADR_PAYS CHAR(2)`, `ADR_EFFET`, `ADR_REF` | Ville et pays non vides |
| `TBREFJUS` justificatif | `JUS_PER`, `JUS_RANG`, clé sur les deux, `JUS_TYPE CHAR(3)`, `JUS_NUMERO VARCHAR(35)`, `JUS_PAYS CHAR(2)`, `JUS_DATE DATE`, `JUS_EFFET`, `JUS_REF` | `CNI`, `PAS`, `TSE` (titre de séjour) pour une personne physique, avec une fin de validité au plus tôt à la date de vérification ; `EXT` (extrait de registre) pour une société, avec une date au plus tard à celle-ci |
| `TBREFUNI` unicité | `UNI_GENRE CHAR(1)`, `UNI_CLE VARCHAR(432)`, `UNI_HOMONYME SMALLINT`, clé sur les trois, `UNI_PER CHAR(10)` | Genre `I` identité ou `S` SIREN. Un SIREN n'a pas d'homonyme. Une seule ligne par genre et par personne |
| `TBREFNCO` nom commercial | `NCO_PER`, `NCO_RANG`, clé sur les deux, `NCO_NOM VARCHAR(70)`, `NCO_DEBUT`, `NCO_FIN` facultatif, `NCO_REF`, `NCO_REF_FIN` facultatif | — |
| `TBREFREP` représentant légal | `REP_SOCIETE`, `REP_RANG`, clé sur les deux, `REP_PER`, `REP_PIECE VARCHAR(35)`, `REP_DEBUT`, `REP_FIN` facultatif, `REP_REF`, `REP_REF_FIN` facultatif | Une société, représentée par une personne physique |
| `TBREFBEF` bénéficiaire effectif | `BEF_SOCIETE`, `BEF_RANG`, clé sur les deux, `BEF_PER`, `BEF_TITRE CHAR(1)`, `BEF_TAUX DECIMAL(5,2)` facultatif, `BEF_DEBUT`, `BEF_FIN` facultatif, `BEF_REF`, `BEF_REF_FIN` facultatif | Titre `C` capital, `V` votes, `A` autre contrôle, `D` à défaut, le représentant. Pour `C` et `V` : taux de 25,01 à 100,00. Personne physique |
| `TBREFDCD` décès | `DCD_PER CHAR(10)` clé, `DCD_DATE DATE`, `DCD_ACTE VARCHAR(35)`, `DCD_REF` | Une seule fois par personne |

Le genre est recopié dans `IDP`, `IDS`, `JUS`, `REP`, `BEF` et `TIT`, et lié à celui de `TBREFPER` par une clé étrangère sur les deux colonnes. La base refuse donc elle-même une société bénéficiaire effectif.

`TBREFUNI` contient les identités **actuelles** seulement : RG-08 interdit deux personnes identiques « en même temps ». C'est la seule table de personnes où une valeur est remplacée ; l'ancienne reste dans `TBREFIDP`.

### Comptes

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBREFCPT` compte | `CPT_NUM CHAR(10)` clé, `CPT_IBAN CHAR(27)`, `CPT_CONVENTION DATE`, `CPT_OUVERTURE DATE`, `CPT_REF` | IBAN unique. Convention au plus tard à l'ouverture |
| `TBREFFOR` forme | `FOR_CPT`, `FOR_RANG`, clé sur les deux, `FOR_FORME CHAR(1)`, `FOR_EFFET`, `FOR_REF` | `I` individuel, `J` joint, `N` indivis. Ensuite, seulement `J` vers `N` ou `J` vers `I` |
| `TBREFETA` état | `ETA_CPT`, `ETA_RANG`, clé sur les deux, `ETA_ETAT CHAR(1)`, `ETA_EFFET`, `ETA_REF` | `O` ouvert, `E` en clôture, `C` clos. Seuls passages : `O`→`E`, `E`→`O`, `E`→`C`. Pas de `C` avec un blocage actif, ni avant la fin du préavis |
| `TBREFTIT` titulaire | `TIT_CPT`, `TIT_PER`, clé sur les deux, `TIT_DEBUT`, `TIT_FIN` facultatif, `TIT_REF`, `TIT_REF_FIN` facultatif | — |
| `TBREFTYP` type de client | `TYP_CPT`, `TYP_PER`, `TYP_RANG`, clé sur les trois, `TYP_TYPE CHAR(1)`, `TYP_EFFECTIF INTEGER`, `TYP_AFFAIRES DECIMAL(15,2)`, `TYP_BILAN DECIMAL(15,2)`, facultatifs, `TYP_EFFET`, `TYP_REF` | `C` consommateur, `M` microentreprise, `E` entreprise. Une société n'est jamais `C`. Pour `M` : moins de 10 personnes, et l'un des deux montants au plus à 2 000 000,00 |
| `TBREFMAN` mandat | `MAN_CPT`, `MAN_RANG`, clé sur les deux, `MAN_PER`, `MAN_DEBUT`, `MAN_TERME` facultatif, `MAN_FIN` facultatif, `MAN_CAUSE CHAR(1)` facultatif, `MAN_REF`, `MAN_REF_FIN` facultatif | Le terme n'est pas avant le début. Fin et cause vont ensemble : `T` terme, `R` révocation, `N` renonciation, `D` décès, `I` indivision, `C` clôture |
| `TBREFBLO` blocage | `BLO_CPT`, `BLO_RANG`, clé sur les deux, `BLO_ETENDUE CHAR(1)`, `BLO_MOTIF CHAR(1)`, `BLO_PIECE VARCHAR(35)`, `BLO_DEBUT`, `BLO_FIN` facultatif, `BLO_RAISON_FIN VARCHAR(70)`, `BLO_PIECE_FIN VARCHAR(35)`, facultatifs, `BLO_REF`, `BLO_REF_FIN` facultatif | Étendue `D` débit ou `T` total. Motif `C` client, `D` décès, `J` justice, `I` interne. La levée a toutes ses colonnes ou aucune. Le compte n'est pas clos |
| `TBREFCLO` demande de clôture | `CLO_CPT`, `CLO_RANG`, clé sur les deux, `CLO_ORIGINE CHAR(1)`, `CLO_DATE`, `CLO_LIMITE DATE`, `CLO_LETTRE DATE` facultatif, `CLO_PIECE VARCHAR(35)` facultatif, `CLO_REF` | `C` client : la limite est le dernier jour pour clore. `B` banque : la limite est le premier jour possible, au moins deux mois après la lettre ; lettre et pièce obligatoires |
| `TBREFREN` renonciation | `REN_CPT`, `REN_RANG`, clé sur les deux, `REN_PER`, `REN_AVERTI CHAR(1)`, `REN_DEBUT`, `REN_FIN` facultatif, `REN_REF`, `REN_REF_FIN` facultatif | `REN_AVERTI` vaut toujours `O` |
| `TBREFDCL` à déclarer | `DCL_CPT`, `DCL_RANG`, clé sur les deux, `DCL_EVENEMENT CHAR(3)`, `DCL_PER CHAR(10)` facultatif, `DCL_DATE`, `DCL_LIMITE`, `DCL_PASSAGE BIGINT` | Limite = date + 7 jours |

### Demandes et traces

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBREFLOT` fichier pris | `LOT_ENVOI INTEGER` clé, `LOT_NOMBRE INTEGER`, `LOT_PASSAGE BIGINT` | — |
| `TBREFRES` résultat d'une ligne, **la trace** | `RES_ENVOI`, `RES_RANG`, clé sur les deux, `RES_SENS CHAR(1)`, `RES_TYPE CHAR(3)`, `RES_AGENT CHAR(6)`, `RES_CLE VARCHAR(35)`, `RES_RESULTAT CHAR(1)`, `RES_DEJA CHAR(1)`, `RES_REF` facultatif, `RES_OBJET CHAR(10)` facultatif, `RES_SIGNAL CHAR(1)` facultatif, `RES_DATE DATE`, `RES_HEURE`, `RES_PASSAGE BIGINT` | `A` en attente, `F` faite, `R` rejetée |
| `TBREFMOT` motifs d'un rejet | `MOT_ENVOI`, `MOT_RANG`, `MOT_ORDRE`, clé sur les trois, `MOT_CODE CHAR(4)` | Le résultat existe |
| `TBREFCLE` clé employée | `CLE_AGENT CHAR(6)`, `CLE_CLE VARCHAR(35)`, clé sur les deux, `CLE_ENVOI`, `CLE_RANG` | Désigne le premier résultat donné pour cette clé |
| `TBREFDEM` demande | `DEM_REF CHAR(21)` clé, `DEM_TYPE CHAR(3)`, `DEM_AGENT CHAR(6)`, `DEM_RECEVABLE CHAR(1)`, `DEM_EMPREINTE CHAR(64)` | Type connu |
| `TBREFDET` contenu, **données personnelles** | `DET_REF`, `DET_LIGNE INTEGER`, clé sur les deux, `DET_RUBRIQUE CHAR(8)`, `DET_RANG SMALLINT`, `DET_VALEUR VARCHAR(70)` | La demande est recevable |
| `TBREFAPP` application | `APP_REF CHAR(21)` clé, `APP_TYPE`, `APP_DEMANDEUR CHAR(6)`, `APP_VALIDEUR CHAR(6)` facultatif, `APP_DATE DATE`, `APP_PASSAGE BIGINT` | La demande existe, avec ce type et ce demandeur, et elle est recevable. **Valideur différent du demandeur**. Valideur absent seulement pour `BLO`, `DCD` et `RMA` |

### Numéros

| Table | Colonnes | Contrôles de la base |
| --- | --- | --- |
| `TBREFNUM` compteurs | `NUM_GENRE CHAR(1)` clé, `NUM_DERNIER BIGINT` | `P` et `C` : 999 999 999 au plus. `I`, ordre de l'IBAN : 99 999 999 999 au plus. Verrouiller cette table, c'est le verrou de R-03 |

### Déclencheurs

| Tables | Ce qui est refusé | Code Db2 |
| --- | --- | --- |
| `PER`, `IDP`, `IDS`, `ADR`, `JUS`, `DCD`, `CPT`, `FOR`, `ETA`, `TYP`, `CLO`, `DCL`, `LOT`, `RES`, `MOT`, `CLE`, `DEM`, `DET`, `APP` | Toute modification, tout effacement | 75001 |
| `NCO`, `REP`, `BEF`, `TIT`, `MAN`, `BLO`, `REN` | Effacer. Modifier autre chose que la fin, ou une fin déjà posée | 75001 |
| `UNI` | Effacer. Changer la personne | 75001 |
| `NUM` | Effacer. Avancer d'autre chose que 1 | 75004 |
| `FOR`, `ETA` | Un passage interdit, un rang qui ne suit pas, clore un compte bloqué ou avant la fin du préavis | 75005 |
| `BLO`, `MAN`, `TIT`, `REN`, `CLO` | Ajouter une ligne à un compte clos | 75005 |
| Tables avec `_EFFET` ou `_DEBUT` | Une date d'effet autre que la journée ouverte. Exception : `MAN_DEBUT` peut être plus tard | 75006 |

### Paramètres

| Code | Type | Valeurs admises | Départ |
| --- | --- | --- | --- |
| `CPT-TITUL-MAXI` | Nombre | 2 à 10 | 4 |
| `CPT-CLOT-JOURS` | Nombre | 1 à 30 | 30 |
| `CPT-CODE-BANQUE` | Texte | `99903` | `99903` |
| `CPT-CODE-GUICHET` | Texte | `00001` | `00001` |

Les valeurs sont posées par `PGSOCACT`, à deux personnes. Sans valeur en vigueur, la demande qui en a besoin donne 12.

## 5. Droits

`SOCEXE` reçoit l'exécution des modules `DAREF`, et aucun droit direct sur une table de `REF`. Les tests du socle sur le catalogue de Db2 sont étendus à ce schéma. Les données personnelles sont dans dix tables : `IDP`, `IDS`, `ADR`, `JUS`, `UNI`, `NCO`, `REP`, `BEF`, `DCD` et `DET`.

## 6. Sous-programmes

### Règles, sans SQL

| Nom | Rôle | Règles |
| --- | --- | --- |
| `SPREFIDE` | Contrôle identité, noms, adresse et caractères | RG-02, 03, 10 |
| `SPREFSIR` | Clé de contrôle d'un SIREN | RG-03 |
| `SPREFAGE` | Dit si une personne est majeure à une date | RG-04 |
| `SPREFJUS` | Contrôle un justificatif à une date | RG-05 |
| `SPREFCLE` | Fabrique l'écriture qui sert à comparer deux identités | RG-08 |
| `SPREFTYP` | Contrôle le type de client | RG-09 |
| `SPREFIBA` | Calcule un IBAN et ses deux clés | RG-12 |
| `SPREFQUA` | Dit si une personne peut tenir un rôle : titulaire, mandataire, représentant, bénéficiaire | RG-04, 06, 13, 21 |
| `SPREFOUV` | Contrôle forme, nombre et qualité des titulaires, représentants et bénéficiaires | RG-06, 07, 13, 14 |
| `SPREFMAN` | Contrôle un mandat, dit s'il est actif à une date | RG-17, 18 |
| `SPREFETA` | Décide un changement d'état ou de forme, nomme chaque condition manquante | RG-15, 16, 22 à 25 |
| `SPREFDEL` | Calcule 7 jours, le délai de clôture, les deux mois de préavis, les trois mois d'un extrait | RG-05, 22, 23, 29 |
| `SPREFRUB` | Contrôle les rubriques attendues pour un type de demande | RG-30 |
| `SPREFACT` | Contrôle agent, clé, référence, et les deux personnes | RG-20, 30, 31 |

Précisions :

- **Caractères admis** : lettres accentuées ou non de l'ISO 8859-15, chiffres, espace, signes courants de l'ASCII, `°` et `€`. Tout autre octet est refusé. Un fichier envoyé par erreur en UTF-8 est reconnu : la suite d'octets d'une lettre accentuée ou de `ł` est refusée.
- **Comparaison** (`SPREFCLE`) : majuscules sans accent, `Œ` devient `OE`, tiret et apostrophe deviennent un espace, les espaces répétés n'en font qu'un. `Anne-Marie` égale `ANNE MARIE`, mais `D'Arc` ne devient pas `Darc`.
- **Signes admis** : ``! " # $ % & ' ( ) * + , - . / : ; = ? @ _``. Sont refusés `< > [ \ ] ^ { | } ~` et l'accent grave seul, ainsi que l'espace insécable. Un texte en UTF-8 dont chaque octet serait admis est reconnu à la suite de ses octets.
- **Valeur entière** : ces sous-programmes reçoivent les 100 positions de la rubrique. Rien n'est coupé avant le contrôle.
- **Donnée absente** : une donnée obligatoire faite seulement de signes, comme `-`, est absente. Une valeur qui commence par un espace est refusée (1002).
- **Pays** : deux lettres majuscules. L'existence du pays n'est pas contrôlée : la spécification ne demande pas de liste.
- **SIREN** : neuf zéros sont refusés (0303). Leur clé est juste, mais ils ne désignent personne.
- **Trois mois d'un extrait** : même convention que RG-23. Si le jour n'existe pas, le délai finit le premier jour du mois suivant : un extrait du 30/11/2026 est encore valable le 28/02/2027.
- **Type de client** : un seul des deux montants sous le seuil suffit pour une microentreprise, comme dans la base. Une `entreprise` aux petits chiffres est acceptée : elle peut appartenir à un groupe qui dépasse les seuils. Un montant s'écrit comme un paramètre du socle : `2000000.00`.
- **IBAN** : le reste de la division par 97 se calcule par morceaux. Aucun nombre ne dépasse 18 chiffres.
- **Deux mois** : Db2 ramène le 31/12 au 28/02. La règle demande le 01/03 : le calcul est donc fait par `SPREFDEL`, jamais par la base, qui vérifie seulement un minimum.
- **Qualité d'une personne** (`SPREFQUA`) : un seul contrôle pour tous les rôles, appelé par `SPREFOUV` et `SPREFMAN`. Titulaire, mandataire et représentant agissent : ils sont connus, vivants, vérifiés et majeurs. Un bénéficiaire est seulement déclaré : il est connu et vivant. Un mandataire, un représentant ou un bénéficiaire inconnu ou décédé donne 1304, comme un titulaire.
- **Clés d'un IBAN** : la clé RIB rend le numéro entier divisible par 97. La clé d'un IBAN français calculé ainsi vaut donc toujours `76` : ce n'est pas une anomalie. Elle est calculée quand même, et comparée à Python.
- **Accords** : `SPREFMAN` et `SPREFETA` reçoivent le nombre de titulaires, le nombre d'accords, et si quelqu'un d'autre a aussi donné le sien. Un accord en trop est refusé : 1802 pour un mandat, 1501 pour un compte.
- **Mandat** : un terme dépassé termine le mandat, même si `PGREFSUI` n'a pas encore posé la fin. Un mandat qui n'a pas commencé peut être révoqué. Une société peut être mandataire.
- **Plusieurs motifs** : `SPREFETA` les donne tous, dans l'ordre du contrôle. Les autres sous-programmes donnent le premier.
- **Déjà fait** : clore un compte clos, ou dénoncer un compte indivis, est accepté sans rien changer.
- **Bénéficiaire à défaut** : il est refusé si la même liste contient un bénéficiaire par le capital, les votes ou un autre contrôle. Plusieurs représentants peuvent être désignés ensemble.
- **Type d'une validation** : elle répète le type de la demande. S'il est différent, le valideur croit valider autre chose : 3002.
- **Rubriques** : une valeur vide compte comme absente. `ACCORD` et les listes de `REP` et de `OUV` commencent à `001`, sans trou. `EFFECTIF`, `AFFAIRES`, `BILAN` et `BENTAUX` portent le rang de leur titulaire ou de leur bénéficiaire. Toutes les autres rubriques ont le rang `001`.
- **Adresse** : elle est donnée en entier, avec la ville et le pays. Dans `MOD`, le numéro, la rue ou le code postal qui manque est donc effacé.

### Traitement d'une demande, sans SQL

Chacun a deux fonctions, **contrôler** et **appliquer**. Appliquer commence toujours par contrôler : les règles sont donc revues à la validation (RG-30) par le même code qu'à la demande.

| Nom | Types de demande |
| --- | --- |
| `SPREFTPE` personnes | `PPH`, `PSO`, `MOD`, `COR`, `JUS`, `NCO`, `REP` |
| `SPREFTOU` ouverture | `OUV` |
| `SPREFTVI` vie du compte | `TYP`, `DEN`, `MAN`, `RMA`, `NMA`, `BLO`, `LEV`, `REN`, `FRE` |
| `SPREFTDC` décès | `DCD` |
| `SPREFTCL` clôture | `CLO`, `CLB`, `RCL`, `CLF` |

### Accès aux données, avec SQL

Les trois règles communes du socle s'appliquent : un module ne décide rien, ne valide rien, et rend le code SQL.

| Nom | Fonctions |
| --- | --- |
| `DAREFNUM` | Verrouiller `REF` pour modifier, ou en partage pour une photo. Donner le numéro suivant |
| `DAREFPER` | Créer une personne, ajouter une version, lire à une date, chercher par identité ou SIREN, justificatifs, noms commerciaux, décès |
| `DAREFLIE` | Représentants et bénéficiaires : ajouter, terminer, lire |
| `DAREFCPT` | Créer un compte, le retenir en partage ou en exclusif, chercher par IBAN, forme, état, titulaires, types, comptes d'une personne |
| `DAREFMDT` | Mandats : ajouter, terminer, lire, chercher ceux d'une personne et les échéances |
| `DAREFBLO` | Blocages : poser, lever, lire les actifs |
| `DAREFCLO` | Demandes de clôture : ajouter, lire la dernière, chercher les retards |
| `DAREFREN` | Renonciations : ajouter, terminer, lire |
| `DAREFDCL` | Inscrire un évènement à déclarer |
| `DAREFDEM` | Demandes, contenu, application |
| `DAREFLOT` | Fichiers pris, résultats, motifs, clés |
| `DAREFCOM` | Donner les comptes et leurs titulaires, l'un après l'autre, à une date |

### Services

`SPREFUSA` et `SPREFNOM` travaillent dans la transaction de l'appelant : ils ne valident pas et n'annulent pas. En cas d'erreur de la base, ils rendent 12, et la zone de réponse est vide : elle ne dit jamais « utilisable ».

`SPREFUSA` reçoit un IBAN **ou** un numéro de compte. Il rend :

| Zone | Valeurs |
| --- | --- |
| Usage | `I` inconnu, `C` clos, `D` bloqué au débit, `T` bloqué en totalité, `U` utilisable |
| Compte | Numéro, IBAN, forme |
| Titulaires | Nombre, puis numéro et type de client de chacun, 10 au plus |

`SPREFNOM` rend les noms l'un après l'autre, car une société en a jusqu'à 11.

`SPCGESOL` rend trois réponses : solde nul ou non, opération en attente ou non, code 12 s'il ne sait pas. La version livrée dans ce lot répond « nul, rien en attente », parce qu'aucune écriture n'existe. Elle est remplacée avant la première écriture de `CGE`. Les tests la remplacent par une version qui répond autre chose, ou qui échoue.

## 7. Déroulement

### `PGREFDEM`, demandes

| Étape | Action | Si elle échoue |
| --- | --- | --- |
| 1 | Se connecter, écrire le début du passage, **valider** | 12 |
| 2 | Lire **tout** le fichier : enveloppe, ordre des lignes, empreinte | 12, aucune demande appliquée |
| 3 | Contrôler le numéro d'envoi. Nouveau : le précédent est terminé et sa réponse écrite. Déjà pris : même empreinte | 12 |
| 4 | Enregistrer l'envoi et le nombre de demandes, **valider** | 12 |
| 5 | Relire le fichier. Pour chaque ligne sans résultat, faire les étapes a à f | — |
| a | Retenir la journée ouverte, puis verrouiller `REF` | 12 après 30 secondes |
| b | Clé déjà employée : même contenu, redonner la première réponse ; autre contenu, rejeter | — |
| c | Contrôler l'agent, la clé et les rubriques, puis donner la référence | Rejet |
| d | Demande : contrôler les règles et garder le contenu. Validation : relire la demande, contrôler les deux personnes, appliquer. Les trois actions immédiates sont appliquées dès la demande | Rejet : revenir au repère, noter les motifs |
| e | Si une donnée a changé : inscrire ce qui est à déclarer, et rendre `COMPTES` à refaire | 12 |
| f | Enregistrer le résultat, **valider** | 12, cette demande est annulée |
| 6 | Écrire la fin du passage : 0, ou 4 s'il y a au moins un rejet, **valider** | 12 |

- Une demande rejetée garde sa référence. Deux cas n'en ont pas : agent ou clé mal écrit, et clé déjà employée avec un autre contenu. Leur rejet est tracé dans `TBREFRES`.
- Une erreur de la base n'est jamais un rejet. Le traitement s'arrête avec 12, et la relance reprend à cette demande.
- Un fichier déjà terminé et rejoué donne le même code que la première fois, sans rien changer.
- Chaque demande porte la date de la journée retenue à l'étape a, même si la journée a fermé pendant le traitement.
- Le contenu est relu à l'étape 5 : une empreinte différente de celle de l'étape 2 arrête le traitement.
- Rien n'est affiché du contenu : seulement le rang, la référence, le numéro et les motifs.

### Effets de chaque demande

| Type | Demande | Effet, en une fois |
| --- | --- | --- |
| `PPH`, `PSO` | Créer une personne ou une société | Numéro, identité, adresse, unicité, et justificatif s'il est fourni |
| `MOD` | Modifier nom, dénomination, forme juridique, adresse, ou ajouter un SIREN | Nouvelle version. Nouveau nom : nouveau justificatif |
| `COR` | Corriger naissance ou SIREN | Nouvelle version, avec un motif |
| `JUS` | Vérifier une personne | Justificatif |
| `NCO` | Ajouter ou retirer un nom commercial | Une période |
| `REP` | Représentants et bénéficiaires d'une société | La liste donnée remplace la liste en vigueur |
| `OUV` | Ouvrir un compte | Numéro, IBAN, forme, état, titulaires, types, déclaration |
| `TYP` | Changer un type de client | Nouvelle version. Devenu consommateur : fin de la renonciation |
| `DEN` | Dénoncer un compte joint | Forme `N`, fin des mandats, déclaration |
| `MAN` | Donner un mandat | Mandat, déclaration |
| `RMA`, `NMA` | Révoquer, renoncer | Fin du mandat, déclaration. `RMA` est immédiat |
| `BLO`, `LEV` | Bloquer, lever | Blocage, ou sa fin. `BLO` est immédiat |
| `DCD` | Décès, immédiat | Tout RG-21, comptes pris par numéro croissant |
| `CLO`, `CLB` | Clôture par le client, par la banque | État `E`, délai calculé |
| `RCL` | Retirer la demande de clôture | État `O` |
| `CLF` | Clore | État `C`, fin des mandats et de la renonciation, déclaration |
| `REN`, `FRE` | Renoncer à la vérification, y mettre fin | Une période |

Précisions que la spécification laissait à la conception :

- **Accord d'une société** : il est donné par l'un de ses représentants légaux en vigueur. Une personne décédée ne donne aucun accord.
- **Dernier représentant** : `REP` ne peut pas laisser sans représentant, ou sans bénéficiaire, une société titulaire d'un compte non clos. Un décès, lui, met toujours fin à la fonction ; le résultat le signale, et la société ne peut plus rien demander avant d'avoir un nouveau représentant.
- **Déclaration** : ouverture, clôture, changement de forme ou de titulaire, début et fin de mandat, changement d'identité ou d'adresse d'un titulaire ou d'un mandataire. Une ligne par compte concerné. Un blocage n'est pas déclaré : ce n'est pas une modification du compte. Un mandat est inscrit à la date où il est enregistré, même s'il commence plus tard.
- **Retirer une clôture** : accord de tous les titulaires si le client l'avait demandée, référence d'une pièce si c'était la banque.
- **Délai de clôture** : calculé à la demande et gardé. Changer `CPT-CLOT-JOURS` ensuite ne change pas les demandes en cours.
- **Signalement au valideur** : homonyme déclaré, ou bénéficiaire désigné à défaut. Il figure dans `REFRETOUR`.

### `PGREFSUI`, suivi du soir

| Étape | Action | Si elle échoue |
| --- | --- | --- |
| 1 | Début du passage, **valider** | 12 |
| 2 | Retenir la journée, verrouiller `REF` | 12 |
| 3 | Mandats dont le terme est atteint : poser la fin, cause `T`, et inscrire la déclaration à la date du terme | 12, tout est annulé |
| 4 | Clôtures demandées par le client et en retard : afficher le compte et ce qui l'empêche. Sans empêchement : « à clore » | 12 si `SPCGESOL` ne répond pas |
| 5 | Fin du passage : 0, ou 4 s'il y a un retard, **valider** | 12 |

Le pouvoir d'un mandataire est toujours jugé sur le terme lui-même. Il ne dépend pas du passage de `PGREFSUI`.

### `PGREFRET` et `PGREFCOM`, écriture des fichiers

| Étape | `PGREFRET` | `PGREFCOM` |
| --- | --- | --- |
| 1 | Début du passage, **valider** | Identique |
| 2 | Lire le dernier fichier pris. S'il n'est pas terminé : 12 | Retenir la journée, prendre `REF` en partage |
| 3 | Numéro d'envoi : celui de `REFDEMANDE` | Dernier envoi du jour ; le suivant si, depuis cet envoi, un passage de `PGREFCOM` a été marqué à refaire |
| 4 | Écrire le fichier sous un nom provisoire | Identique |
| 5 | Noter l'envoi et la fin, **valider** | Identique |

- L'envoi n'est noté qu'après l'écriture. Une panne avant l'étape 5 ne laisse donc aucun numéro sans fichier.
- Le nom définitif est donné par le lancement si le code est 0 ou 4, comme au socle.
- `REFPRM` choisit le mode de `PGREFCOM` : `J` pour la journée ouverte, `R` pour réécrire le dernier envoi, à sa date. Le mode `R` sert si le fichier s'est perdu, même après la fermeture.

## 8. Fichiers

L'enveloppe est celle du socle, et le total des montants vaut zéro. Caractères en ISO 8859-15.

### `REFDEMANDE` 1.0, 120 caractères, émetteur `AGE`

| Demande ou validation | Position | Format |
| --- | --- | --- |
| Type, `1` | 1 | `X(1)` |
| Sens : `D` demande, `V` validation | 2 | `X(1)` |
| Type de demande | 3 à 5 | `X(3)` |
| Agent | 6 à 11 | `X(6)` |
| Clé | 12 à 46 | `X(35)` |
| Référence validée, à espaces pour une demande | 47 à 67 | `X(21)` |
| Réserve | 68 à 120 | |

| Rubrique | Position | Format |
| --- | --- | --- |
| Type, `2` | 1 | `X(1)` |
| Nom de la rubrique | 2 à 9 | `X(8)` |
| Rang, à partir de `001` | 10 à 12 | `9(3)` |
| Valeur, cadrée à gauche | 13 à 112 | `X(100)` |
| Réserve | 113 à 120 | |

La valeur a 100 positions pour 70 caractères utiles au plus : une valeur trop longue arrive entière et se voit refusée, au lieu d'être coupée en silence. Une validation n'a pas de rubrique.

| Type | Rubriques obligatoires | Rubriques facultatives |
| --- | --- | --- |
| `PPH` | `NOM`, `PRENOMS`, `NAISDATE`, `NAISVILL`, `NAISPAYS`, `ADRVILLE`, `ADRPAYS` | `SIREN`, `ADRNUM`, `ADRRUE`, `ADRCP`, `JUSTYPE`, `JUSNUM`, `JUSPAYS`, `JUSDATE`, `HOMONYME` |
| `PSO` | `DENOMIN`, `FORMEJUR`, `SIREN`, `ADRVILLE`, `ADRPAYS` | `ADRNUM`, `ADRRUE`, `ADRCP`, `JUSTYPE`, `JUSNUM`, `JUSPAYS`, `JUSDATE` |
| `MOD` | `PERSONNE`, et au moins une autre | `NOM`, `PRENOMS`, `DENOMIN`, `FORMEJUR`, `SIREN`, adresse, justificatif, `HOMONYME` |
| `COR` | `PERSONNE`, `RAISON`, et au moins une autre | `NAISDATE`, `NAISVILL`, `NAISPAYS`, `SIREN`, `HOMONYME` |
| `JUS` | `PERSONNE`, `JUSTYPE`, `JUSNUM`, `JUSPAYS`, `JUSDATE` | — |
| `NCO` | `PERSONNE`, `SENS`, `NOMCOM` | — |
| `REP` | `PERSONNE`, `REPRES`, `PIECE`, `BENEF`, `BENTITRE` | `BENTAUX` |
| `OUV` | `FORME`, `CONVDATE`, `TITUL`, `TYPECLI` | `EFFECTIF`, `AFFAIRES`, `BILAN` |
| `TYP` | `COMPTE`, `TITUL`, `TYPECLI` | `EFFECTIF`, `AFFAIRES`, `BILAN` |
| `DEN` | `COMPTE`, `ACCORD` | — |
| `MAN` | `COMPTE`, `MANDATAI`, `DEBUT`, `ACCORD` | `TERME` |
| `RMA`, `NMA` | `COMPTE`, `MANDATAI`, `ACCORD` | — |
| `BLO` | `COMPTE`, `ETENDUE`, `MOTIF`, `PIECE` | — |
| `LEV` | `COMPTE`, `BLOCAGE`, `RAISON`, `PIECE` | — |
| `DCD` | `PERSONNE`, `DCDDATE`, `PIECE` | — |
| `CLO` | `COMPTE`, `ACCORD` | — |
| `CLB` | `COMPTE`, `LETTRE`, `PIECE` | — |
| `RCL` | `COMPTE` | `ACCORD`, `PIECE` |
| `CLF` | `COMPTE` | — |
| `REN` | `COMPTE`, `ACCORD`, `AVERTI` | — |
| `FRE` | `COMPTE`, `ACCORD` | — |

Le rang relie les rubriques entre elles : `TITUL` 002 et `TYPECLI` 002 parlent du même titulaire. Un justificatif est donné en entier ou pas du tout. Une rubrique inconnue, en double ou sans son obligatoire est un rejet. `LEV` cite le rang du blocage, donné par `REFRETOUR` quand il a été posé.

### `REFRETOUR` 1.0, 120 caractères, émetteur `REF`

| Résultat | Position | Format |
| --- | --- | --- |
| Type, `1` | 1 | `X(1)` |
| Sens, type de demande, agent, clé : recopiés | 2 à 46 | `X(45)` |
| Résultat : `A` en attente, `F` faite, `R` rejetée | 47 | `X(1)` |
| Déjà traitée, `O` ou `N` | 48 | `X(1)` |
| Référence | 49 à 69 | `X(21)` |
| Numéro de personne ou de compte | 70 à 79 | `X(10)` |
| IBAN, pour un compte | 80 à 113 | `X(34)` |
| Signalement : `H` homonyme, `D` bénéficiaire à défaut, `S` société sans représentant | 114 | `X(1)` |
| Rang du blocage posé, sinon `000` | 115 à 117 | `9(3)` |
| Réserve | 118 à 120 | |

| Motif d'un rejet | Position | Format |
| --- | --- | --- |
| Type, `2` | 1 | `X(1)` |
| Code motif | 2 à 5 | `9(4)` |
| Réserve | 6 à 120 | |

Un résultat rejeté est suivi d'un ou de plusieurs motifs. Pour RG-08, le numéro est celui de la personne déjà connue.

### `COMPTES` 1.0, 80 caractères, émetteur `REF`

| Compte | Position | Format |
| --- | --- | --- |
| Type, `1` | 1 | `X(1)` |
| Numéro de compte | 2 à 11 | `X(10)` |
| IBAN | 12 à 45 | `X(34)` |
| Forme : `I`, `J`, `N` | 46 | `X(1)` |
| État : `O`, `E`, `C` | 47 | `X(1)` |
| Blocage : `N` aucun, `D` débit, `T` total | 48 | `X(1)` |
| Date d'ouverture | 49 à 56 | `9(8)` |
| Date de clôture, ou `00000000` | 57 à 64 | `9(8)` |
| Nombre de titulaires en vigueur | 65 à 66 | `9(2)` |
| Réserve | 67 à 80 | |

| Titulaire, après son compte | Position | Format |
| --- | --- | --- |
| Type, `2` | 1 | `X(1)` |
| Numéro de compte | 2 à 11 | `X(10)` |
| Numéro de personne | 12 à 21 | `X(10)` |
| Type de client : `C`, `M`, `E` | 22 | `X(1)` |
| Réserve | 23 à 80 | |

Les comptes sont triés par numéro. Les comptes clos y restent : sans eux, un compte clos semblerait inconnu. Aucun nom n'y figure : celui qui en a besoin appelle `SPREFNOM`.

### `REFPRM`, 80 caractères, un enregistrement

Mode `J` ou `R` en 1, espaces ensuite.

### JCL

| Travail | Rôle | Quand |
| --- | --- | --- |
| `REFJ0100` | `PGREFDEM`, puis `PGREFRET`, puis parution de `REFRETOUR` | À chaque fichier de demandes |
| `REFJ0200` | `PGREFSUI`, puis `PGREFCOM`, puis parution de `COMPTES` | Chaque soir, avant `SOCJ0100` |

Ils suivent les règles du socle : fichiers temporaires, puis parution par une copie. Ils ne seront pas exécutés : aucun z/OS n'est disponible.

## 9. Changements dans le socle

| Changement | Pourquoi |
| --- | --- |
| `TBSOCENV` accepte un envoi sans empreinte si l'émetteur est `SOC` **ou `REF`**, et `DASOCENV` reconnaît les deux | Aujourd'hui, seul `SOC` peut émettre |
| Nouvelle table `TBSOCINV` : `INV_NUMERO BIGINT` clé, le passage à refaire, et `INV_PASSAGE BIGINT`, celui qui l'a rendu faux. `DASOCPAS` marque le dernier passage **réussi** du jour, même si une relance a échoué ensuite, et `PGSOCFER` nomme le traitement avec la raison `A REFAIRE` | R-11. Servira à tous les périmètres |
| `DASOCCNX` attend la version 9 de la base | Cinq scripts s'ajoutent (section 11). La version attendue suit le dernier script du dépôt : 5 après l'étape 1, 9 après l'étape 4 |
| Outils : noms, traçabilité, installation et précompilation acceptent plusieurs périmètres | Ils ne connaissent que `SOC` |

La spécification du socle passe en 1.2 : SOC-RG-05 précise qu'un traitement attendu dont le résultat est devenu faux compte comme absent.

## 10. Règles, motifs et tests

Les trois exemples de chaque règle sont testés : en Gherkin si la règle se vérifie sans base, sinon en Python avec Db2.

| Règle | Composants | Barrière de la base | Motifs | Tests en plus |
| --- | --- | --- | --- | --- |
| RG-01 | `DAREFNUM` | `NUM` 75004, bornes | — | Annulation : le numéro n'est pas perdu |
| RG-02 | `SPREFIDE`, `SPSOCDAT` | `IDP` | 0201 donnée absente, 0202 date fausse ou à venir | Chaque donnée absente |
| RG-03 | `SPREFIDE`, `SPREFSIR` | `IDS` | 0301 donnée absente, 0302 clé fausse, 0303 pas 9 chiffres | Propriété : comparaison avec Python |
| RG-04 | `SPREFAGE` | — | 0401 mineur | Né un 29 février ; propriété sur 100 ans |
| RG-05 | `SPREFJUS`, `SPREFDEL` | `JUS` | 0501 périmé, 0502 extrait trop vieux, 0503 type impossible, 0504 incomplet, 0505 extrait à venir, 0506 date impossible | Fins de mois |
| RG-06 | `SPREFQUA`, `SPREFOUV`, `SPREFMAN` | — | 0601 personne non vérifiée | Titulaire, mandataire, représentant |
| RG-07 | `SPREFOUV` | `BEF`, `REP` | 0701 sans représentant, 0702 sans bénéficiaire, 0703 taux de 25 ou moins, 0704 défaut alors qu'un autre existe, 0705 pouvoir sans pièce, 0706 pas une personne physique, 0707 désigné à défaut sans être représentant, 0708 taux absent, en trop ou mal écrit, 0709 titre inconnu | 25,00 et 25,01 |
| RG-08 | `SPREFCLE`, `DAREFPER` | Clé de `UNI` | 0801 déjà connue, 0802 SIREN déjà connu, 0803 homonyme déclaré sans raison | Deux créations en même temps ; chaque lettre accentuée |
| RG-09 | `SPREFTYP` | `TYP` | 0901 type impossible, 0902 chiffres absents, 0903 trop grande, 0904 chiffre mal écrit, 0905 chiffres donnés pour un consommateur | 9 et 10 personnes, 2 000 000,01 |
| RG-10 | `SPREFIDE` | Longueurs | 1001 trop long, 1002 caractère refusé, 1003 ville ou pays absent, 1004 pays mal écrit, 1005 texte vide | Les 256 octets ; fichier en UTF-8 |
| RG-11 | `SPREFTPE`, `DAREFPER` | 75001 | 1101 justificatif absent, 1102 raison absente, 1103 donnée réservée à une correction, 1104 rien à changer | Lecture à chaque date |
| RG-12 | `SPREFIBA`, `DAREFNUM` | IBAN unique, `NUM` | — | Propriété : clés comparées à Python |
| RG-13 | `SPREFQUA`, `SPREFOUV`, `SPREFTOU` | `CPT` | 1301 convention à venir, 1302 nombre de titulaires, 1303 société non individuelle, 1304 personne inconnue ou décédée, 1305 forme inconnue, 1306 date de convention impossible | Panne après chaque appel |
| RG-14 | `SPREFOUV` | Clé de `TIT` | 1401 trop de titulaires, 1402 deux fois la même personne, 1403 non consommateur | Maximum changé par paramètre |
| RG-15 | `SPREFETA`, `SPREFTVI` | `FOR` 75005 | 1501 pas un titulaire, 1502 compte individuel | Fin de tous les mandats |
| RG-16 | `SPREFETA` | `ETA` 75005 | 1601 passage interdit | Les neuf passages possibles |
| RG-17 | `SPREFMAN` | `MAN` | 1701 accord incomplet, 1702 début passé, 1703 terme avant le début, 1704 déjà titulaire, 1705 mandat déjà en cours, 1706 date impossible | Demandé par un mandataire |
| RG-18 | `SPREFMAN`, `PGREFSUI` | Fin unique, 75001 | 1801 mandat déjà terminé, 1802 pas autorisé, 1803 aucun mandat | Terme un jour non ouvrable |
| RG-19 | `SPREFTVI`, `DAREFBLO` | `BLO` | 1901 pièce absente, 1902 étendue ou motif inconnu | Toutes les combinaisons de deux blocages |
| RG-20 | `SPREFACT`, `DAREFDEM` | `APP` | 2001 blocage déjà levé ou inconnu | Levée directe sans valideur |
| RG-21 | `SPREFTDC` | Clé de `DCD` | 2101 date à venir ou avant la naissance, 2102 déjà décédée | Panne après chaque appel ; défunt sur cinq comptes |
| RG-22 | `SPREFDEL`, `PGREFSUI` | `CLO` | 2201 accord incomplet | 30e jour, puis retard ; chaque empêchement |
| RG-23 | `SPREFDEL`, `SPREFETA` | `ETA` 75005 | 2301 préavis non écoulé, 2302 lettre à venir, 2303 lettre ou pièce absente, 2304 date de lettre impossible | Lettre du 28 au 31/12 |
| RG-24 | `SPREFETA`, `SPREFTCL`, `SPCGESOL` | `ETA` 75005 | 2401 pas en clôture, 2402 bloqué, 2403 solde non nul, 2404 opération en attente | Les conditions ensemble ; `CGE` muet |
| RG-25 | `SPREFETA` | 75001, 75005 | 2501 compte clos | Chaque type de demande sur un compte clos |
| RG-26 | `SPREFUSA`, `DAREFCPT` | Verrou du compte | — | Blocage pendant une opération ; base arrêtée |
| RG-27 | `SPREFTVI`, `DAREFREN` | `REN` | 2701 consommateur, 2702 non averti, 2703 déjà active, 2704 aucune en cours | Devenu consommateur |
| RG-28 | `SPREFNOM`, `SPREFTPE` | — | 2801 onzième nom, 2802 personne sans SIREN, 2803 nom déjà donné ou inconnu | Compte joint ; nom retiré |
| RG-29 | `DAREFDCL`, `SPREFDEL` | Limite de `DCL` | — | Panne entre l'évènement et l'inscription ; chaque évènement |
| RG-30 | `SPREFACT`, `SPREFRUB` | `APP` | 3001 même personne, 3002 référence inconnue ou rejetée, 3003 déjà validée, 3004 rubrique absente, 3005 rubrique inconnue ou en double, 3006 pas de validation pour ce type, 3007 type de demande inconnu, 3008 rang impossible, 3009 plus de 300 rubriques | Chaque règle devenue fausse entre demande et validation |
| RG-31 | `SPREFACT`, `DAREFLOT` | `CLE`, `RES` 75001 | 3101 même clé, autre contenu, 3102 agent ou clé mal écrit, 3103 ni demande ni validation, 3104 référence donnée pour une demande | Recherche de chaque donnée personnelle du jeu d'essai dans les traces et les sorties |

Un compte ou une personne absents de la base donnent `0001` et `0002`. Les motifs `00xx` ne viennent d'aucune règle ; ceux qui arrêtent tout le fichier, avec 12, sont :

| Motif | Raison |
| --- | --- |
| 0010 | Fichier absent, vide, illisible ou abîmé |
| 0011 | Un envoi manque |
| 0012 | Même numéro, autre contenu |
| 0013 | Fichier précédent non terminé, ou sa réponse non écrite |
| 0014 | Aucune journée ouverte |
| 0015 | Paramètre sans valeur |
| 0016 | Numérotation épuisée |
| 0017 | `CGE` ne répond pas |
| 0018 | Fichier modifié pendant le traitement |
| 0021 à 0033 | Appel impossible d'un sous-programme de règles : c'est un défaut du programme qui appelle |

Pannes de la section 8 de la spécification :

| Panne | Test |
| --- | --- |
| Relance du même jour | Dix relances du même fichier : une seule fois chaque effet, `REFRETOUR` identique |
| Arrêt en cours de traitement | Programme tué à chaque demande, puis relancé |
| Arrêt pendant un décès | La base échoue à chaque appel : tout ou rien |
| Fichier absent, vide ou tronqué | Fichier coupé à chaque enregistrement |
| Deux ouvertures en même temps | Deux programmes ensemble : IBAN qui se suivent |
| Deux créations de la même personne en même temps | Une seule réussit, l'autre reçoit 0801 et le numéro |
| Blocage pendant une clôture | Dans les deux ordres |
| La journée ferme pendant le traitement | Fermeture lancée entre deux demandes : deux dates, sans rejet |
| Base arrêtée, verrou trop long | 12, puis relance |
| `CGE` ne répond pas | 12, compte toujours en clôture |

En plus de la spécification : demande appliquée après `COMPTES` (la journée ne ferme pas, puis ferme quand il est refait) ; `COMPTES` perdu et refait après la fermeture, comparé octet par octet ; base livrée en 0.1.0 et mise à jour sans perte.

Durée et volumes : 60 journées avec des demandes chaque jour, puis les quatre mesures de la section 9 de la spécification avec 10 000 personnes et 12 000 comptes.

## 11. Rangement et ordre de construction

Les composants `REF` rejoignent les dossiers du socle. Scripts de la base : `SOC005-perimetres.sql`, `REF006-tables.sql`, `REF007-declencheurs.sql`, `REF008-droits.sql`, `REF009-parametres.sql`.

Chaque ligne est une PR, avec ses tests écrits d'abord.

| Ordre | Contenu | Ce que cela prouve |
| --- | --- | --- |
| 1 | Changements du socle (section 9), outils à plusieurs périmètres | Le socle marche toujours, et une base 0.1.0 se met à jour |
| 2 | Règles des personnes : `IDE`, `SIR`, `AGE`, `JUS`, `CLE`, `TYP`, et `DEL` pour les trois mois d'un extrait | Les règles 02 à 05 et 08 à 10, sans base |
| 3 | Règles des comptes et des demandes : `IBA`, `QUA`, `OUV`, `MAN`, `ETA`, `RUB`, `ACT`, et les autres délais de `DEL` | Les règles 06, 07, 12 à 18, 20, 22 à 25, 30 et 31, et les délais de 29, sans base. Les règles 19 et 21 viennent aux étapes 8 et 9 |
| 4 | Scripts de `REF` | Les barrières |
| 5 | Modules `DAREF` | L'accès à la base, les verrous |
| 6 | `PGREFDEM`, `SPREFTPE`, `PGREFRET` | **Une personne créée à deux, du fichier à la réponse** |
| 7 | `SPREFTOU` | Un compte s'ouvre, avec son IBAN |
| 8 | `SPREFTVI`, `SPREFUSA`, `SPREFNOM` | Mandats, blocages, réponse aux autres périmètres |
| 9 | `SPREFTDC` | Un décès, tout ou rien |
| 10 | `SPREFTCL`, `SPCGESOL`, `PGREFSUI` | Un compte se clôture, un retard se voit |
| 11 | `PGREFCOM`, JCL, lancement du soir | La journée ne ferme pas sans `COMPTES` |
| 12 | Pannes, simultanéité, volumes, 60 journées | Les critères d'acceptation |

## 12. Limites et points à prouver

**Limites acceptées pour ce lot :**

- **Décès enregistré par erreur.** Une seule personne l'enregistre, et la spécification ne prévoit pas de l'annuler. Lever les blocages reste possible à deux, mais la personne resterait notée décédée, et son ancien compte joint ne lui reviendrait pas. À spécifier avec les successions ;
- un compte dont un titulaire indivis ou unique est décédé ne peut pas être clôturé avant le règlement des successions ;
- une valeur de plus de 100 caractères est coupée par l'émetteur avant d'arriver : nous ne pouvons pas le voir.

**Prouvé le 25/12/2026** sur Db2 12.1.4, dans deux bases jetables supprimées ensuite, avec une partie des tables :

| Point | Résultat |
| --- | --- |
| Compte lié à un passage inconnu du socle | Refusé (-530) |
| IBAN en double ; identité de 432 caractères en double | Refusés (-803) ; acceptée pour un homonyme déclaré |
| Ouverture sans valideur, ou validée par le demandeur | Refusée (-545) |
| Ouverture déguisée en blocage pour éviter le valideur | Refusée (-530) |
| Blocage sans valideur | Accepté |
| Clore sans demande, clore un compte bloqué, bloquer ou rouvrir un compte clos, sauter un rang | Refusés (75005) |
| Retirer une clôture ; lever le blocage puis clore | Acceptés |
| Lever deux fois un blocage, changer sa pièce | Refusés (75001) |
| Bénéficiaire à 25,01 %, à 25,00 %, sans taux | Accepté, refusé, refusé (-545) |
| Société bénéficiaire effectif, même en mentant sur son genre | Refusée (-530) |
| Limite de déclaration à 8 jours au lieu de 7 | Refusée (-545) |
| Changer une contrainte du socle dans la transaction d'un script | Accepté |
| `SPREFUSA` et un blocage en même temps, dans les deux ordres | Le second attend le premier |
| Deux demandes ensemble ; une demande pendant `COMPTES` | La seconde attend la première |
| Une demande sur un compte, une question sur un autre ; deux questions sur le même | Personne n'attend |

Ces essais fixent trois points :

- **Une lecture simple ne suffit pas.** Pendant qu'un blocage s'enregistre, elle rend sans attendre l'ancien état : « utilisable ». `SPREFUSA` lit donc toujours avec `WITH RS USE AND KEEP SHARE LOCKS`. Un test échouera si cette option disparaît.
- La ligne du compte ne change jamais. Une demande la verrouille par une lecture `WITH RS USE AND KEEP EXCLUSIVE LOCKS`.
- **Db2 rend majeure un jour trop tôt une personne née un 29 février** : il donne le 28/02, la règle demande le 01/03. L'âge est calculé par `SPREFAGE`, jamais par la base.

**À prouver pendant la construction :** modules de deux schémas dans un même programme, avec les deux compilateurs ; durée de `COMPTES` nettement sous les 30 secondes de l'attente d'un verrou.
