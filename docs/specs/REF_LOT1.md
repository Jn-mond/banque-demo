# Spécification — Référentiel clients et comptes (`REF`), lot 1

- Statut : **validée le 24/12/2026**, avec les quatre choix de la section 10
- Version de la spécification : 1.0, du 24/12/2026
- Cadre : [cadrage](../CADRAGE.md), décisions D-01 à D-17 ; [méthode](../METHODE.md) ; [socle](SOC_LOT1.md)

## 1. But

Après ce lot, la banque sait qui sont ses clients et quels comptes ils détiennent. Un compte s'ouvre, reçoit un mandataire, se bloque, se débloque et se clôture, avec une trace de chaque étape. Les autres périmètres obtiennent d'un seul endroit la réponse à une question simple : ce compte peut-il être débité ou crédité aujourd'hui ?

## 2. Périmètre

| Inclus | Exclu, et pourquoi |
| --- | --- |
| Personnes physiques majeures et capables, entrepreneurs individuels compris | Mineurs et majeurs protégés : la représentation légale est un sujet à part |
| Sociétés immatriculées en France, avec leurs représentants et bénéficiaires effectifs | Associations, fiducies, sociétés étrangères : autres justificatifs, autres identifiants |
| Compte courant en euros : individuel, joint, indivis | Épargne et crédit : hors cadrage |
| Mandataires (procuration) | Opérations soumises à plusieurs signatures : `VIR`, phase 3 |
| Blocages : demande du client, décès, décision de justice, décision interne | Montant saisi et somme laissée au client : il faut un solde, donc `CGE` |
| Clôture demandée par le client ou par la banque | Règlement d'une succession, comptes inactifs : il faut des écritures, donc après `CGE` |
| Renonciation à la vérification du bénéficiaire, noms commerciaux | La vérification elle-même : `INS`, phase 7 |
| Dates à déclarer à FICOBA | Fichier de déclaration : `DEC`, phase 8 |
| | Sanctions, personnes politiquement exposées, niveau de risque : `FIL`, phase 4 |
| | Solde, découvert autorisé : `CGE` et `ARR` |

Les sujets repoussés sont repris en section 13, pour ne pas être perdus.

## 3. Vocabulaire

| Terme | Sens exact dans ce lot |
| --- | --- |
| Personne | Personne physique ou société connue de la banque, à quelque titre que ce soit |
| Client | Personne qui est titulaire d'au moins un compte non clos |
| Titulaire | Personne à qui le compte appartient |
| Compte individuel | Un seul titulaire |
| Compte joint | Plusieurs titulaires ; chacun peut agir seul |
| Compte indivis | Plusieurs titulaires ; ils agissent tous ensemble |
| Mandataire | Personne autorisée par les titulaires à faire fonctionner le compte |
| Représentant légal | Personne qui engage une société |
| Bénéficiaire effectif | Personne physique qui contrôle une société |
| Personne vérifiée | Personne dont l'identité a été contrôlée sur un justificatif |
| Blocage | Interdiction de débiter un compte, ou de le débiter et de le créditer, avec un motif et une référence |
| Préavis | Temps minimal entre l'annonce de la clôture par la banque et la clôture |

Une demande qui ne respecte pas une règle est **rejetée** : elle ne change rien, son motif cite le numéro de la règle, et les autres demandes du fichier continuent. Le traitement rend alors le code 4. Les codes 0, 4, 12 et 16 ont le sens donné par le socle.

## 4. Règles de gestion

Sauf mention contraire, la journée ouverte est celle du mercredi 23/12/2026. Les journées suivantes sont le 24/12, puis le 28/12. Toutes les règles de date utilisent la date comptable (D-06), jamais l'horloge.

### Personnes

#### REF-RG-01 — Un numéro stable, sans signification

- **Règle** : une personne reçoit un numéro de 10 caractères : `P` puis 9 chiffres. Un compte reçoit `C` puis 9 chiffres. Le numéro ne change jamais et n'est jamais réattribué. Il ne contient ni nom, ni date, ni agence, ni IBAN.
- **Source** : décision du projet D-02
- **Si elle n'est pas respectée** : code 12, rien n'est enregistré
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Première personne créée | `P000000001` |
| Limite acceptée | Création après `P999999998` | `P999999999` |
| Première valeur refusée | Création suivante | Code 12 : la numérotation ne repart pas à zéro |

#### REF-RG-02 — Identité complète d'une personne physique

- **Règle** : une personne physique a un nom, au moins un prénom, une date de naissance réelle, une commune et un pays de naissance. Un entrepreneur individuel est une personne physique, avec un SIREN en plus.
- **Source** : S1, art. R561-5 ; S2, § 28, 29 et 51
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Nom, prénom, 29/02/1988, Lyon, FR | Acceptée |
| Limite acceptée | Née à l'étranger : commune et pays de naissance renseignés | Acceptée |
| Première valeur refusée | Née le 29/02/1987 | Rejet : cette date n'existe pas |

#### REF-RG-03 — Identité complète d'une société

- **Règle** : une société a une dénomination, une forme juridique, un SIREN et l'adresse de son siège. Le SIREN a 9 chiffres et sa clé de contrôle est juste.
- **Source** : S1, art. R561-5 ; S2, § 51 ; clé de contrôle (formule de Luhn) : S9
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | SIREN `999999907` | Accepté |
| Limite acceptée | SIREN `999999915`, le nombre valide suivant | Accepté |
| Première valeur refusée | SIREN `999999908` | Rejet : clé fausse |

La clé juste ne prouve pas que la société existe : les SIREN de la démonstration sont fictifs.

#### REF-RG-04 — Majorité

- **Règle** : une personne physique a 18 ans révolus à la date comptable où elle devient titulaire, mandataire ou représentant légal. Une personne née un 29 février est majeure le 1er mars.
- **Source** : S5 (compte individuel) et S6 (compte joint) pour les titulaires ; décision du projet pour les autres et pour le 29 février
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Née le 14/07/1990 | Acceptée |
| Limite acceptée | Née le 23/12/2008 | Acceptée : 18 ans ce jour |
| Première valeur refusée | Née le 24/12/2008 | Rejet |

#### REF-RG-05 — Un justificatif valable

- **Règle** : l'identité est vérifiée sur un justificatif. Personne physique : un document officiel avec photographie, non périmé à la date comptable de la vérification. Société : un extrait de registre de moins de trois mois à cette date. Le type, le numéro, le pays et la date du justificatif sont conservés.
- **Source** : S1, art. R561-5-1 ; S2, § 35, 36 et 41
- **Si elle n'est pas respectée** : rejet, la personne reste non vérifiée
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Passeport valable jusqu'au 10/05/2031 | Vérifiée |
| Limite acceptée | Carte valable jusqu'au 23/12/2026 ; extrait du 24/09/2026 | Vérifiée |
| Première valeur refusée | Carte valable jusqu'au 22/12/2026 ; extrait du 23/09/2026 | Rejet |

Si la banque travaille un samedi, la date comptable est celle du lundi : une pièce qui expire le dimanche est donc refusée. C'est la lecture la plus prudente.

#### REF-RG-06 — Rien sans identité vérifiée

- **Règle** : une personne non vérifiée peut être enregistrée. Elle ne peut être ni titulaire, ni mandataire, ni représentant légal.
- **Source** : S1, art. L561-5 et L561-8 ; S2, § 51 à 53 et 180
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Ouverture pour une personne vérifiée | Acceptée |
| Limite acceptée | Personne vérifiée le jour même, avant l'ouverture | Acceptée |
| Première valeur refusée | Compte joint dont un seul des deux titulaires est vérifié | Rejet de l'ouverture entière |

#### REF-RG-07 — Qui engage et qui contrôle une société

- **Règle** : une société devient titulaire seulement si elle a au moins un représentant légal, dont le pouvoir est justifié, et au moins un bénéficiaire effectif. Un bénéficiaire effectif détient plus de 25 % du capital ou des droits de vote, ou exerce le contrôle d'une autre façon. Si aucun n'est trouvé, le représentant légal est retenu, et ce cas est noté.
- **Source** : S1, art. L561-5, R561-1 et R561-5-4 ; S2, § 51 à 53 et 90
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Un gérant ; un associé à 60 % | Acceptée |
| Limite acceptée | Associé à 25,01 % | Il est bénéficiaire effectif |
| Première valeur refusée | Associé à 25,00 %, déclaré au titre du capital | Rejet : le seuil n'est pas dépassé |

#### REF-RG-08 — Une personne n'est enregistrée qu'une fois

- **Règle** : deux personnes physiques n'ont pas en même temps les mêmes nom, prénoms, date et lieu de naissance. Deux sociétés n'ont pas le même SIREN. Pour comparer, majuscules, accents, tirets, apostrophes et espaces répétés ne comptent pas. Un vrai homonyme n'est accepté que si la demande le déclare ; il est alors signalé au valideur.
- **Source** : décision du projet
- **Si elle n'est pas respectée** : rejet, le numéro déjà attribué est donné
- **Exemples**, `LEFÈVRE Anne-Marie`, née le 14/07/1990 à Lyon, étant connue :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | `LEFÈVRE Anne-Marie`, née le 15/07/1990 à Lyon | Acceptée : une autre personne |
| Limite acceptée | Mêmes données, homonyme déclaré | Acceptée, signalée au valideur |
| Première valeur refusée | `Lefevre Anne Marie`, mêmes date et lieu | Rejet, avec le numéro existant |

Un homonyme n'est jamais possible pour une société.

#### REF-RG-09 — Type de client

- **Règle** : pour chaque compte, chaque titulaire porte un type : `consommateur`, `microentreprise` ou `entreprise`. Une société n'est jamais consommateur. Une personne physique sans SIREN l'est toujours. Une microentreprise emploie moins de 10 personnes, et son chiffre d'affaires ou son bilan ne dépasse pas 2 millions d'euros. Le type est daté.
- **Source** : S8, art. 4, point 36, et recommandation 2003/361/CE
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Personne physique sans SIREN, `consommateur` | Accepté |
| Limite acceptée | Société, 9 personnes, 2 000 000,00 € de chiffre d'affaires, `microentreprise` | Accepté |
| Première valeur refusée | Société, 10 personnes, `microentreprise` | Rejet |

Un entrepreneur individuel qui a aussi un usage privé est donc enregistré une seule fois, avec deux types : `consommateur` pour le compte privé, `microentreprise` ou `entreprise` pour l'autre.

#### REF-RG-10 — Nom et adresse, jamais coupés

- **Règle** : nom, prénoms, dénomination et nom commercial ont chacun 70 caractères au plus. L'adresse est structurée : numéro (16), rue (70), code postal (16), ville (35) et pays (2). Ville et pays sont obligatoires. Une valeur trop longue ou un caractère que la base ne sait pas porter est refusé, jamais modifié.
- **Source** : `VirementSepa`, RG-11 et RG-17 ; socle, section 5, « Caractères »
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | `Société Générale d'Œuvres du Rhône` | Acceptée, relue à l'identique |
| Limite acceptée | Nom de 70 caractères | Accepté |
| Première valeur refusée | Nom de 71 caractères, ou contenant `ł` | Rejet |

#### REF-RG-11 — Une modification garde l'ancienne valeur

- **Règle** : modifier une personne ajoute une version, datée de la date comptable. L'ancienne version reste lisible. Le numéro, la date et le lieu de naissance, et le SIREN ne changent que par une **correction**, qui donne un motif. Un changement de nom ou de dénomination demande un nouveau justificatif (REF-RG-05).
- **Source** : décision du projet, dans l'esprit de D-04 ; S2, § 181 (identité à revoir si elle n'est plus exacte)
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Nouvelle adresse le 24/12 | Adresse du 23/12 : l'ancienne ; du 24/12 : la nouvelle |
| Limite acceptée | Deux adresses le même jour | La dernière s'applique, les deux restent lisibles |
| Première valeur refusée | Nouveau nom sans justificatif | Rejet |

### Comptes

#### REF-RG-12 — L'IBAN est calculé et ne sert qu'une fois

- **Règle** : la banque attribue l'IBAN à l'ouverture. Il contient le code banque et le code guichet (paramètres), un numéro d'ordre de 11 chiffres, la clé RIB et la clé de l'IBAN. Un IBAN attribué n'est jamais redonné, même après la clôture.
- **Source** : D-02 ; structure et clé : ISO 13616, registre SWIFT ; clé RIB : S10
- **Si elle n'est pas respectée** : code 12, aucun compte n'est ouvert
- **Exemples**, avec la banque fictive `99903` et le guichet `00001` :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Premier compte | `FR7699903000010000000000123` |
| Limite acceptée | Numéro 99 999 999 999 | `FR7699903000019999999999914` |
| Première valeur refusée | Compte suivant | Code 12 |

#### REF-RG-13 — Ouverture

- **Règle** : un compte est ouvert avec sa forme, son ou ses titulaires, leur type de client pour ce compte et la date de signature de la convention. Il est `OUVERT` à la date comptable. Un compte `individuel` a exactement un titulaire ; une société n'a que des comptes individuels.
- **Source** : S5 ; décision du projet pour les sociétés
- **Si elle n'est pas respectée** : rejet, ni compte ni IBAN ne sont créés
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Un titulaire vérifié, convention du 21/12/2026 | Compte `OUVERT` le 23/12 |
| Limite acceptée | Convention signée le 23/12/2026 | Compte `OUVERT` |
| Première valeur refusée | Convention datée du 24/12/2026 | Rejet : signature à venir |

#### REF-RG-14 — Compte joint

- **Règle** : un compte joint a au moins deux titulaires différents, tous personnes physiques et tous consommateurs pour ce compte. Leur nombre maximal est le paramètre `CPT-TITUL-MAXI`, compris entre 2 et 10, avec 4 comme valeur de départ. Chaque titulaire peut agir seul.
- **Source** : S6 ; nombre maximal et usage privé : décision du projet
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Deux titulaires | Accepté |
| Limite acceptée | Quatre titulaires | Accepté |
| Première valeur refusée | Cinq titulaires, ou deux fois la même personne | Rejet |

#### REF-RG-15 — Le compte joint devient indivis si un titulaire le dénonce

- **Règle** : un seul titulaire suffit pour dénoncer un compte joint. Le compte devient `indivis` à la date comptable : toute opération demande alors l'accord de tous. Les mandats en cours prennent fin. Un compte indivis ne redevient jamais joint, et aucun titulaire n'est ajouté ni retiré par une demande.
- **Source** : S6 ; fin des mandats, absence de retour et liste fixe : décision du projet
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Dénonciation par un des deux titulaires | Compte `indivis` |
| Limite acceptée | Seconde dénonciation par l'autre titulaire | Acceptée, déjà fait, aucun changement |
| Première valeur refusée | Dénonciation par un mandataire | Rejet |

#### REF-RG-16 — États d'un compte

- **Règle** : un compte est `OUVERT`, `EN CLÔTURE` ou `CLOS`. Il passe d'`OUVERT` à `EN CLÔTURE` quand la clôture est demandée, revient à `OUVERT` si la demande est retirée, et passe d'`EN CLÔTURE` à `CLOS`. Aucun autre passage n'existe. Le blocage n'est pas un état : il s'ajoute à l'un des deux premiers.
- **Source** : décision du projet
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | `OUVERT`, clôture demandée | `EN CLÔTURE` |
| Limite acceptée | `EN CLÔTURE`, demande retirée | `OUVERT` |
| Première valeur refusée | `OUVERT`, passage direct à `CLOS` | Rejet |

### Mandataires

#### REF-RG-17 — Donner un mandat

- **Règle** : un mandat est donné par tous les titulaires du compte à une personne vérifiée qui n'en est pas titulaire. Il a une date de début, au plus tôt la date comptable, et peut avoir une date de fin. Le mandataire peut faire fonctionner le compte. Il ne peut ni le clôturer, ni le dénoncer, ni donner un mandat.
- **Source** : S7 ; S2, § 51 à 53 ; accord de tous les titulaires : décision du projet, la source ne le dit pas
- **Si elle n'est pas respectée** : rejet
- **Exemples**, sur un compte joint à deux titulaires :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Accord des deux titulaires, à partir du 28/12/2026 | Mandat actif le 28/12 |
| Limite acceptée | Début le 23/12/2026, fin le 23/12/2026 | Mandat actif ce seul jour |
| Première valeur refusée | Accord d'un seul titulaire, ou début le 22/12/2026 | Rejet |

#### REF-RG-18 — Fin d'un mandat

- **Règle** : un mandat prend fin à sa date de fin, incluse ; à sa révocation par un titulaire ; à la renonciation du mandataire ; au décès du mandataire ou d'un titulaire, même sur un compte joint ; à la clôture du compte. Un seul titulaire suffit pour révoquer. Hors échéance, la fin s'applique dès son enregistrement.
- **Source** : code civil, art. 2003 (S4) ; S7 ; compte à plusieurs titulaires : décision du projet, la source ne le traite pas
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Révocation le 23/12 | Mandat terminé, plus aucun pouvoir |
| Limite acceptée | Fin prévue le 24/12/2026 | Actif le 24/12, terminé le 28/12 |
| Première valeur refusée | Révocation d'un mandat déjà terminé par décès | Rejet : la cause de fin ne change pas |

### Blocages

#### REF-RG-19 — Un blocage a une cause

- **Règle** : un blocage porte sur un compte et donne son étendue (`débit`, ou `total` pour débit et crédit), son motif (`client`, `décès`, `justice` ou `interne`), la référence de la pièce et sa date. Plusieurs blocages peuvent coexister. Le compte reste bloqué tant qu'il en reste un, avec l'étendue la plus large.
- **Source** : décision du projet ; origine des saisies : S3, art. L162-1
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Un blocage `débit` pour `justice` | Débit refusé, crédit accepté |
| Limite acceptée | Deux blocages, on lève le premier | Le second bloque toujours |
| Première valeur refusée | Blocage sans référence de pièce | Rejet |

#### REF-RG-20 — Bloquer vite, débloquer à deux

- **Règle** : une seule personne suffit pour poser un blocage : il s'applique aussitôt. Le lever demande deux personnes, un motif et une pièce. Un blocage levé reste lisible.
- **Source** : décision du projet, D-15. Poser un blocage protège, le lever expose
- **Si elle n'est pas respectée** : rejet, le compte reste bloqué
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Blocage posé par `AGT001` | Actif aussitôt |
| Limite acceptée | Levée demandée par `AGT001`, validée par `AGT002` | Blocage levé |
| Première valeur refusée | Levée demandée et validée par `AGT001` | Rejet |

#### REF-RG-21 — Décès d'une personne

- **Règle** : le décès est enregistré avec sa date et la référence de l'acte. En une seule fois : ses comptes individuels reçoivent un blocage `débit` pour `décès`, et ses comptes indivis un blocage `total` ; ses comptes joints restent utilisables par les autres titulaires, et un compte joint dont il ne reste qu'un titulaire devient individuel ; les mandats concernés prennent fin (REF-RG-18). La personne ne peut plus rien demander, ni recevoir de compte ou de mandat.
- **Source** : S4 et S6. Sur un compte individuel, des virements reçus restent possibles ; sur un compte indivis, ni dépôt ni retrait
- **Si elle n'est pas respectée** : annulation complète, code 12 en cas de panne ; rejet si la date est postérieure à la date comptable
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Décès du 20/12, un compte individuel et un compte joint à deux | Le premier est bloqué au débit, le second devient individuel et reste utilisable |
| Limite acceptée | Décès daté du 23/12/2026 | Accepté |
| Première valeur refusée | Décès daté du 24/12/2026 | Rejet |

Avec un compte indivis, celui-ci est bloqué au débit et au crédit. Le défunt reste connu comme ancien titulaire du compte joint : la succession peut avoir des droits sur le solde au jour du décès. Les héritiers peuvent demander un blocage de ce compte.

### Clôture

#### REF-RG-22 — Clôture demandée par le client

- **Règle** : la clôture est demandée par le titulaire, ou par tous les titulaires d'un compte joint ou indivis. Elle est gratuite et sans motif. Le compte est clos au plus tard 30 jours civils après la demande. Le nombre de jours est le paramètre `CPT-CLOT-JOURS`, compris entre 1 et 30.
- **Source** : S1, art. L312-1-1 ; S5 et S6
- **Si elle n'est pas respectée** : demande incomplète : rejet. Délai dépassé : alerte, code 4, chaque jour, avec le numéro du compte et ce qui empêche la clôture (REF-RG-24) ; il peut toujours être clos
- **Exemples**, demande du 23/12/2026 :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Clôture le 28/12/2026 | Compte `CLOS`, code 0 |
| Limite acceptée | Clôture le 22/01/2027, 30e jour | Compte `CLOS`, code 0 |
| Première valeur refusée | Toujours `EN CLÔTURE` le 25/01/2027 | Alerte, code 4 |

#### REF-RG-23 — Clôture décidée par la banque

- **Règle** : la banque respecte un préavis d'au moins deux mois, compté depuis la date de sa lettre. Si le jour n'existe pas dans le mois d'arrivée, le préavis finit le premier jour du mois suivant. La date de la lettre et sa référence sont conservées.
- **Source** : S1, art. L312-1-1 ; S5 ; jour manquant : décision du projet, en faveur du client
- **Si elle n'est pas respectée** : rejet, le compte reste `EN CLÔTURE`
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Lettre du 23/12/2026, clôture le 01/03/2027 | Acceptée |
| Limite acceptée | Clôture le 23/02/2027 | Acceptée |
| Première valeur refusée | Clôture le 22/02/2027 | Rejet : il manque un jour |

Avec une lettre du 31/12/2026, la première date possible est le 01/03/2027.

#### REF-RG-24 — Conditions pour clore

- **Règle** : un compte devient `CLOS` seulement s'il est `EN CLÔTURE`, sans blocage, avec un solde nul et aucune opération en attente. Le solde et les opérations en attente sont donnés par leurs propriétaires, jamais recopiés ici.
- **Source** : décision du projet D-01 et D-05
- **Si elle n'est pas respectée** : rejet, chaque condition manquante est nommée. Si la réponse sur le solde ne peut pas être obtenue : code 12
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Solde 0,00, aucun blocage | `CLOS` |
| Limite acceptée | Dernier blocage levé le jour même | `CLOS` |
| Première valeur refusée | Solde de 0,01 ou de −0,01 | Rejet |

Avant la phase 2, il n'existe aucune écriture : tout solde est nul. Le point de contrôle existe quand même dès ce lot, et il est testé avec un `CGE` simulé.

#### REF-RG-25 — Un compte clos l'est pour toujours

- **Règle** : un compte `CLOS` n'est jamais rouvert ni modifié. Il reste lisible, avec sa date et son motif de clôture. Ses mandats prennent fin.
- **Source** : décision du projet, dans l'esprit de D-04
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Lecture d'un compte clos | Compte, état `CLOS` et date |
| Limite acceptée | Même demande de clôture rejouée | Déjà fait, code 0 |
| Première valeur refusée | Nouveau mandat sur un compte clos | Rejet |

### Services rendus aux autres périmètres

#### REF-RG-26 — Une seule réponse sur l'usage d'un compte

- **Règle** : à partir d'un IBAN ou d'un numéro de compte, `REF` répond : compte inconnu, clos, bloqué au débit, bloqué en totalité ou utilisable. Il donne aussi la forme du compte et ses titulaires. La réponse vaut pour la journée ouverte. Aucun périmètre ne décide à partir d'une copie. Une demande sur un compte `EN CLÔTURE` non bloqué répond « utilisable ».
- **Source** : D-01 et D-10
- **Si elle n'est pas respectée** : base inaccessible : code 12, jamais « utilisable » par défaut
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | IBAN d'un compte ouvert | Utilisable au débit et au crédit |
| Limite acceptée | Compte bloqué `débit` | Crédit possible, débit refusé |
| Première valeur refusée | IBAN bien formé, non tenu par la banque | Compte inconnu |

`VIR` traduira ces réponses en codes de rejet : AC01 (inconnu), AC04 (clos), AC06 (bloqué).

#### REF-RG-27 — Renoncer à la vérification du bénéficiaire

- **Règle** : un titulaire non consommateur pour un compte peut renoncer, pour ce compte, à la vérification de ses ordres groupés. La renonciation est datée et mentionne que le client a été averti des conséquences. Il peut y mettre fin à tout moment, avec effet dès l'enregistrement.
- **Source** : règlement (UE) n° 260/2012, art. 5 quater, § 6 et 7, lu pour `VirementSepa` ([analyse](https://github.com/Jn-mond/bancaire-vir/blob/main/docs/analyses/VERIFICATION_BENEFICIAIRE.md))
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Compte d'une entreprise, client averti | Renonciation active |
| Limite acceptée | Compte d'une microentreprise | Renonciation active |
| Première valeur refusée | Compte d'un consommateur, ou client non averti | Rejet |

#### REF-RG-28 — Les noms qui désignent le titulaire

- **Règle** : `REF` fournit, pour un compte, le nom de tous ses titulaires en vigueur et, pour une société ou un entrepreneur individuel, ses noms commerciaux. Un nom commercial appartient à une seule personne et n'est jamais accepté pour un consommateur sans SIREN. Une personne a 10 noms commerciaux au plus.
- **Source** : exigence de la vérification du bénéficiaire, socle, section 14 ; limite de 10 : décision du projet
- **Si elle n'est pas respectée** : rejet
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Société avec deux noms commerciaux | Trois noms fournis |
| Limite acceptée | Dixième nom commercial | Accepté |
| Première valeur refusée | Onzième nom commercial | Rejet |

#### REF-RG-29 — Ce qui devra être déclaré à FICOBA

- **Règle** : chaque ouverture, clôture ou modification d'un compte, de ses titulaires ou de ses mandataires est inscrite dans une liste à déclarer, avec sa date et sa date limite, sept jours civils plus tard. Rien n'est envoyé : la phase 8 produira le fichier simulé.
- **Source** : code général des impôts, art. 1649 A ; annexe IV, art. 164 FB à 164 FD (S11). Le délai était d'un mois jusqu'au 30/04/2025
- **Si elle n'est pas respectée** : l'évènement et son inscription sont validés ensemble ou pas du tout, code 12
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Ouverture le 23/12/2026 | À déclarer, limite le 30/12/2026 |
| Limite acceptée | Ouverture et clôture le même jour | Deux lignes, dans l'ordre |
| Première valeur refusée | Panne entre l'ouverture et l'inscription | Aucun compte ouvert, aucune ligne |

### Demandes et traces

#### REF-RG-30 — Deux personnes, sauf pour protéger

- **Règle** : toute demande qui crée ou change une donnée de `REF` est saisie par une personne et validée par une autre. Les règles sont contrôlées à la demande, puis de nouveau à la validation. Trois actions s'appliquent sans attendre : poser un blocage, enregistrer un décès, révoquer un mandat.
- **Source** : D-15 ; socle, SOC-RG-18
- **Si elle n'est pas respectée** : rejet, et le rejet est tracé
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Ouverture demandée par `AGT001`, validée par `AGT002` | Compte ouvert |
| Limite acceptée | Ouverture demandée, pas encore validée | En attente, aucun IBAN attribué |
| Première valeur refusée | Pièce valable le 23/12, périmée à la validation du 24/12 | Rejet |

#### REF-RG-31 — Une demande, une référence, une trace

- **Règle** : chaque demande reçoit une référence `REF` (SOC-RG-13). Rejouée avec la même clé et le même contenu, elle n'a pas de second effet (SOC-RG-14). La trace garde l'action, la personne ou le compte, les deux agents, la date comptable, l'heure réelle et le résultat. Elle ne contient ni nom, ni date de naissance, ni numéro de pièce.
- **Source** : D-07 et D-15 ; SOC-RG-19 et SOC-RG-20 ; D-14 pour les données personnelles
- **Si elle n'est pas respectée** : code 12, la demande n'est pas appliquée
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Première demande du jour | `REF202612230000000001` |
| Limite acceptée | Même demande renvoyée après une coupure | Même référence, un seul compte ouvert |
| Première valeur refusée | Même clé, autre titulaire | Rejet, le premier compte ne change pas |

## 5. Données

Les noms des tables et des programmes sont fixés à la conception.

| Donnée | Format | Obligatoire | Propriétaire | Donnée personnelle |
| --- | --- | --- | --- | --- |
| Numéro de personne, numéro de compte | `CHAR(10)` | Oui | `REF` | Oui, indirectement |
| Nom, prénoms, nom commercial, dénomination | `VARCHAR(70)` chacun | Selon le cas | `REF` | Oui, pour une personne physique |
| Date, commune et pays de naissance | `DATE`, `VARCHAR(70)`, `CHAR(2)` | Personne physique | `REF` | Oui |
| Forme juridique, SIREN | `VARCHAR(35)`, `CHAR(9)` | Société ; SIREN aussi pour un entrepreneur individuel | `REF` | Oui, pour un entrepreneur individuel |
| Adresse structurée | Voir REF-RG-10 | Oui | `REF` | Oui |
| Justificatif : type, numéro, pays, date | `CHAR(3)`, `VARCHAR(35)`, `CHAR(2)`, `DATE` | Pour vérifier | `REF` | Oui |
| Date de décès, référence de l'acte | `DATE`, `VARCHAR(35)` | Non | `REF` | Oui |
| IBAN | `CHAR(27)`, dans une zone de 34 dans les fichiers | Oui | `REF` | Oui |
| Forme, état et type de client du compte | Codes contrôlés | Oui | `REF` | Oui, indirectement |
| Mandat, blocage, renonciation | Dates, codes, référence de pièce | Selon le cas | `REF` | Oui |
| Pourcentage du bénéficiaire effectif | `DECIMAL(5,2)`, de 0,00 à 100,00 | S'il est déclaré au titre du capital | `REF` | Oui |

**Données fictives.** Tous les noms, SIREN, IBAN et pièces sont inventés (D-14). Le code banque `99903` n'est utilisé par aucune banque de l'annuaire de `VirementSepa`. Il n'a pas été comparé à la liste officielle des codes interbancaires : c'est une vérification à faire avant la phase 3.

**Données volontairement absentes.** La copie de la pièce d'identité, le téléphone, l'adresse électronique, la nationalité, la profession et les revenus : aucune règle de ce lot ne s'en sert. Le modèle `CBS` les prévoit ; ils entreront avec la règle qui en a besoin.

**Conservation.** Données d'identité et justificatifs : 5 ans après la fin de la relation, c'est-à-dire après la clôture du dernier compte (S1, art. L561-12 ; S2, § 186). Traces : 10 ans, comme au socle. Aucune purge n'est écrite dans ce lot ; la date de départ du délai est enregistrée dès la clôture.

## 6. Échanges avec les autres périmètres

| Sens | Avec | Contenu | Contrat et version |
| --- | --- | --- | --- |
| Entrée | Agence simulée | Demandes, puis validations | `REFDEMANDE` 1.0 |
| Sortie | Agence simulée | Résultat de chaque demande : référence, numéro attribué, IBAN, ou motif du rejet | `REFRETOUR` 1.0 |
| Sortie | Tous | Comptes en fin de journée : numéro, IBAN, forme, état, blocage, titulaires | `COMPTES` 1.0 |
| Service | Tous | Usage d'un compte pendant la journée (REF-RG-26) | Interface de sous-programme |
| Service demandé | `CGE` | Solde nul et absence d'opération en attente (REF-RG-24) | Interface de sous-programme, simulée jusqu'à la phase 2 |

Chaque fichier suit les règles du socle : enveloppe, version et numéro d'envoi (SOC-RG-15 à SOC-RG-17). `REFDEMANDE` est rejeté en entier s'il est abîmé, mais une demande fausse n'arrête pas les suivantes.

Le traitement qui produit `COMPTES` devient un traitement attendu : la journée ne ferme pas sans lui (SOC-RG-05).

## 7. Écritures comptables

Aucune. Ce lot ne déplace pas d'argent.

## 8. Pannes et reprise

| Panne | Comportement attendu | Reprise |
| --- | --- | --- |
| Relance du même jour | Les demandes déjà traitées gardent leur référence, sans second effet | Aucune |
| Arrêt en cours de traitement | Chaque demande est appliquée en entier ou pas du tout. Les demandes déjà validées restent | Relancer le même fichier : il reprend où il s'est arrêté |
| Arrêt pendant l'enregistrement d'un décès | Ni blocage, ni fin de mandat : tout ou rien | Relancer |
| Fichier absent, vide ou tronqué | Code 12, aucune demande n'est appliquée | Redemander le fichier |
| Deux ouvertures en même temps | Deux IBAN différents | Aucune |
| Deux créations simultanées de la même personne | Une seule réussit, l'autre est rejetée (REF-RG-08) | Aucune |
| Blocage posé pendant une clôture | L'un attend l'autre. Le compte n'est jamais à la fois `CLOS` et bloqué | Aucune |
| La journée ferme pendant le traitement | Chaque demande porte la date de la journée ouverte au moment où elle est validée | Aucune |
| Base arrêtée, verrou trop long | Code 12, la demande en cours est annulée | Rétablir, relancer |
| `CGE` ne répond pas | Aucune clôture, code 12 | Rétablir, relancer |

## 9. Volumes et délais

Objectifs du projet, mesurés sur le poste de développement :

| Élément | Volume prévu | Délai |
| --- | --- | --- |
| Personnes et comptes | 10 000 personnes, 12 000 comptes | — |
| Demandes par jour | 500 | Moins de 60 secondes |
| Réponse sur l'usage d'un compte | 10 000 à la suite | Moins de 30 secondes |
| Fichier `COMPTES` | 12 000 comptes | Moins de 30 secondes |

## 10. Questions ouvertes

Aucune. Les choix suivants ont été validés le 24/12/2026 : ce sont des décisions.

| N° | Décision | Pourquoi | Possibilité écartée |
| --- | --- | --- | --- |
| 1 | **Garder `REF` dans le dépôt `banque-demo`**. La décision D-17 est modifiée dans le [cadrage](../CADRAGE.md), section 10 | `REF` valide ses données dans la même transaction que la date et la trace du socle. Séparer les dépôts obligerait à livrer le socle comme un paquet et à accorder deux versions à chaque changement | Un dépôt `banque-ref`, avec une copie versionnée du socle. `VirementSepa` garde de toute façon le sien |
| 2 | **Repousser après `CGE`** les saisies chiffrées, les comptes inactifs et le règlement des successions | Tous dépendent d'un solde ou de la dernière opération. Les spécifier maintenant obligerait à les refaire | Les écrire dès maintenant avec un solde simulé |
| 3 | **Adultes capables et sociétés immatriculées seulement** | Couvre toutes les phases suivantes | Ajouter les associations ou les mineurs, au prix de nouvelles règles de représentation |
| 4 | **Deux personnes pour toute création ou modification**, une seule pour protéger (REF-RG-30) | Un changement de nom ou d'adresse est aussi une porte d'entrée pour la fraude | Une seule personne pour l'adresse et les noms commerciaux |

## 11. Critères d'acceptation

- [x] Chaque règle a une source et trois exemples
- [x] Les écritures sont équilibrées : sans objet dans ce lot
- [ ] Les pannes de la section 8 ont un comportement défini, et chacune est provoquée par un test
- [x] La section 10 ne contient plus que des décisions
- [ ] Un compte s'ouvre, se bloque, se débloque et se clôture, et sa trace raconte chaque étape
- [ ] 60 journées simulées avec des demandes chaque jour, sans intervention
- [ ] Aucune donnée personnelle dans les traces ni dans les comptes rendus d'exécution, vérifié par un test
- [ ] Mêmes résultats avec GnuCOBOL et Visual COBOL, avec une vraie base Db2

## 12. Reprise du modèle `CBS`

Tables `T_CLIENT`, `T_COMPTE` et `T_RELATION_CLI_CPT`, lues le 24/12/2026.

| Élément de `CBS` | Décision | Raison |
| --- | --- | --- |
| Personne physique et société dans la même table, contrôles de valeurs | Garder le principe | Un seul numéro, un seul endroit |
| Relation entre client et compte, avec dates | Garder le principe | Titulaires et mandataires y sont datés |
| IBAN comme clé du compte | Écarter | D-02 |
| Soldes, taux et découvert dans le compte | Écarter | Propriété de `CGE` et de `ARR` (D-01, D-05) |
| Numéro de client qui contient l'agence et le type | Écarter | Il devient faux si l'un des deux change (REF-RG-01) |
| Bloqué et saisi comme états du compte | Écarter | Un seul état possible : le second blocage efface le premier (REF-RG-19) |
| Adresse en un seul texte | Écarter | Les virements demandent la ville et le pays à part (REF-RG-10) |
| Dates du système par défaut | Écarter | D-06 |
| Modification qui écrase l'ancienne valeur | Écarter | REF-RG-11 |

## 13. Exigences transmises aux phases suivantes

| Phase | Exigence | Origine |
| --- | --- | --- |
| 2. `CGE` | Fournir le contrôle « solde nul et rien en attente ». Il remplace la simulation **avant** la première écriture | REF-RG-24 |
| 2. `CGE` | Aucune écriture sur un compte sans interroger REF-RG-26 dans la même transaction | REF-RG-26 |
| Après `CGE` | Saisie : solde indisponible, régularisation pendant quinze jours ouvrables, somme laissée au client | S3, art. L162-1 |
| Après `CGE` | Compte inactif : douze mois sans opération ni nouvelle du titulaire, ou douze mois après un décès sans héritier connu | S1, art. L312-19 |
| Après `CGE` | Succession : frais d'obsèques, répartition, clôture | S4 |
| 3. `VIR` | Le fichier `COMPTES` et le service REF-RG-26 remplacent `CPVIRCPT`. Un blocage limité au débit n'y existe pas : un crédit y serait refusé à tort | Cadrage, section 5 |
| 3. `VIR` | Accord de tous les titulaires pour un compte indivis | REF-RG-15 |
| 4. `FIL` | Sanctions, gel des avoirs, personnes politiquement exposées, niveau de risque, réexamen des dossiers et des pièces périmées | S2 |
| 8. `DEC` | Fichier FICOBA à partir de la liste à déclarer | REF-RG-29 |

## 14. Sources

Légifrance refuse la lecture automatique. La dernière colonne dit donc ce qui a vraiment été lu le 24/12/2026.

| N° | Texte | Lecture |
| --- | --- | --- |
| S1 | Code monétaire et financier : [L312-1-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038614561), [L312-19](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037825384), L561-5, L561-8, [L561-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041577784), [R561-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041592220), [R561-5-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043332956), R561-5-4 | Extraits rendus par la recherche, recoupés avec S2 et S5. Textes entiers **non lus** |
| S2 | ACPR, [lignes directrices sur l'identification et la connaissance de la clientèle](https://acpr.banque-france.fr/sites/default/files/media/2022/05/11/20220404_lignes_directrices_revisees_relatives_identification_verification_connaissance.pdf), version de 2022 | Paragraphes 28 à 41, 51 à 53, 90, 180, 181 et 186 lus. Existence d'une version plus récente non vérifiée |
| S3 | Code des procédures civiles d'exécution, [L162-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025025793) | Extraits rendus par la recherche. Texte entier **non lu** |
| S4 | [Que devient le compte en cas de décès](https://www.service-public.gouv.fr/particuliers/vosdroits/F1451) ; code civil, art. 2003 | Page lue, vérifiée par l'administration le 22/06/2026. Article : extraits |
| S5 | [Compte individuel](https://www.service-public.gouv.fr/particuliers/vosdroits/F2413) | Page lue, vérifiée le 22/05/2026 |
| S6 | [Compte joint](https://www.service-public.gouv.fr/particuliers/vosdroits/F10412) | Page lue, vérifiée le 24/07/2026 |
| S7 | [Procuration sur un compte](https://www.service-public.gouv.fr/particuliers/vosdroits/F1474) | Page lue, vérifiée le 05/11/2026 |
| S8 | Directive (UE) 2015/2366, [art. 4](https://www.legislation.gov.uk/eudr/2015/2366/article/4), et [définition européenne des PME](https://eur-lex.europa.eu/FR/legal-content/summary/micro-small-and-medium-sized-enterprises-definition-and-scope.html) | Extraits rendus par la recherche |
| S9 | [Structure du SIREN](https://en.wikipedia.org/wiki/SIREN_code) et clé de Luhn | Source secondaire ; page de l'Insee non trouvée |
| S10 | [Le RIB et l'IBAN](https://www.banque-france.fr/fr/a-votre-service/particuliers/mieux-connaitre-moyens-paiement/rib-iban-bic), Banque de France, pour la structure ; [calcul de la clé RIB](https://www.dcode.fr/verification-rib) | Extraits. La source du calcul est secondaire ; les exemples ont été recalculés et leurs deux clés sont justes |
| S11 | Code général des impôts, annexe IV, [art. 164 FC](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043973399) ; [BOFiP](https://bofip.impots.gouv.fr/bofip/13094-PGP.html) pour les données déclarées | Sept jours depuis le 01/05/2025, d'après l'extrait de l'article. Le BOFiP, lu en entier, dit encore un mois : il date de 2023 |
