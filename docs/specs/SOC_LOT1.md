# Spécification — Socle (`SOC`), lot 1

- Statut : **validée le 23/12/2026**, avec les quatre choix de la section 10
- Version de la spécification : 1.2, du 25/12/2026. Les précisions de la section 16 ont été validées avec la conception du socle, celle de la section 17 avec la conception du référentiel
- Cadre : [cadrage](../CADRAGE.md), décisions D-01 à D-17 ; [méthode](../METHODE.md)

## 1. But

Après ce lot, la banque a une date comptable unique, qui avance d'un jour ouvrable à la fois et jamais par erreur. Chaque périmètre à venir trouve ici les mêmes règles pour les dates, les paramètres, les références, les échanges et les traces. Le traitement qui ferme et ouvre la journée sert de programme témoin : il passe par la base, un fichier d'échange, les deux compilateurs et la CI.

## 2. Périmètre

| Inclus | Exclu, et pourquoi |
| --- | --- |
| Journée comptable : ouverture, fermeture, relance | Écritures et soldes : `CGE`, phase 2 |
| Calendrier des jours ouvrables | Clients, comptes et mandataires : `REF`, phase 1 |
| Paramètres datés | Écrans de saisie : aucun en phase 0, les demandes arrivent par fichier |
| Références uniques et rejeu sans second effet | Droits complets par rôle : `FIL`, phase 4. Ici, seulement la double validation |
| Règles des fichiers échangés entre périmètres | Raccordement de `VirementSepa` : phase 3. Rien ne change pour lui dans ce lot |
| Journal des traitements et des actions sensibles | Clôture mensuelle et annuelle : `CGE`, phase 2 |
| Normes communes et preuve technique : Db2, double compilation, CI | Exécution sur z/OS : phase 8 |

## 3. Vocabulaire

| Terme | Sens exact dans ce lot |
| --- | --- |
| Journée comptable | Journée de travail de la banque, désignée par sa **date comptable**. Elle est `OUVERTE` ou `FERMÉE` |
| Jour ouvrable | Jour où T2, le système de paiement de l'Eurosystème, est ouvert |
| Heure réelle | Date et heure de l'horloge. Elle est notée dans les traces, mais ne décide jamais d'une règle |
| Traitement attendu | Traitement qui doit avoir réussi avant que la journée puisse fermer |
| Référence | Identifiant attribué par la banque à une opération, unique pour toujours |
| Clé de demande | Identifiant choisi par le demandeur, qui permet de reconnaître une demande déjà reçue |
| Contrat | Description versionnée d'un fichier échangé entre deux périmètres |
| Action sensible | Action qui change une date, un calendrier, un paramètre ou la liste des traitements attendus |

Codes retour, communs à toute la banque et repris de `VirementSepa` :

| Code | Sens | Effet |
| --- | --- | --- |
| 0 | Normal, ou déjà fait | La suite s'exécute |
| 4 | Terminé avec une alerte ou des rejets | La suite s'exécute |
| 12 | Erreur technique ou donnée illisible | Arrêt, rien n'est validé |
| 16 | Contrôle comptable ou bouclage faux | Arrêt, rien n'est validé |

Tout autre code est traité comme 12.

## 4. Règles de gestion

Les exemples partent du mercredi 23/12/2026. Le 24/12 est ouvrable. T2 est fermé du vendredi 25 au dimanche 27/12, et rouvre le lundi 28/12.

### Journée comptable

#### SOC-RG-01 — Une seule journée ouverte

- **Règle** : il existe au plus une journée `OUVERTE` à la fois.
- **Source** : décision du projet D-06
- **Si elle n'est pas respectée** : code 12, aucune journée ne change d'état
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Le 23/12 est `FERMÉE`, on ouvre le 24/12 | Le 24/12 est la seule `OUVERTE` |
| Limite acceptée | Première ouverture de la banque, aucune journée connue | La journée initiale est `OUVERTE` |
| Première valeur refusée | Le 23/12 est `OUVERTE`, on ouvre le 24/12 | Code 12, le 23/12 reste seul ouvert |

#### SOC-RG-02 — La date suivante est calculée, jamais saisie

- **Règle** : la nouvelle date comptable est le premier jour ouvrable du calendrier après la journée fermée. Aucun jour ouvrable n'est sauté.
- **Source** : décision du projet D-06 ; calendrier : S1
- **Si elle n'est pas respectée** : code 12, aucune journée n'est ouverte
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Fermeture du 23/12/2026 | Ouverture du 24/12/2026 |
| Limite acceptée | Fermeture du 24/12/2026 | Ouverture du 28/12/2026 |
| Première valeur refusée | Fermeture du dernier jour ouvrable du calendrier | Code 12 : aucun jour suivant connu |

La banque arrêtée trois jours rattrape ses journées une par une, dans l'ordre. La seule date saisie est celle de la première journée, à l'installation : c'est une action sensible (SOC-RG-18), et elle doit être un jour ouvrable.

#### SOC-RG-03 — Fermer deux fois ne fait rien de plus

- **Règle** : une demande de fermeture nomme la date à fermer. Si cette journée est déjà `FERMÉE`, la demande réussit et aucune journée ne change d'état. Le passage est tracé, et le fichier de la journée ouverte est réécrit à l'identique.
- **Source** : décisions du projet D-07 et D-16
- **Si elle n'est pas respectée** : code 12 si la date n'est ni la journée ouverte, ni une journée déjà fermée
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Fermer le 23/12, qui est `OUVERTE` | 23/12 `FERMÉE`, 24/12 `OUVERTE`, code 0 |
| Limite acceptée | La même demande relancée | Code 0, le 24/12 reste ouvert, le 28/12 ne l'est pas |
| Première valeur refusée | Fermer le 24/12 alors que le 23/12 est `OUVERTE` | Code 12, aucun changement |

#### SOC-RG-04 — Fermeture et ouverture ensemble

- **Règle** : la fermeture d'une journée, l'ouverture de la suivante et leur trace sont validées ensemble, ou pas du tout.
- **Source** : décision du projet D-16
- **Si elle n'est pas respectée** : annulation complète, code 12
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Aucune panne | Les trois changements sont visibles ensemble |
| Limite acceptée | Arrêt juste après la validation, avant le fichier de la journée | La relance produit le fichier, sans avancer la date |
| Première valeur refusée | Arrêt juste avant la validation | Le 23/12 est toujours `OUVERTE`, aucune trace de réussite |

#### SOC-RG-05 — Pas de fermeture tant qu'un traitement manque

- **Règle** : une journée ferme seulement si le dernier passage de chaque traitement attendu ce jour-là a rendu 0 ou 4. Un passage réussi dont le résultat est devenu faux ensuite est **à refaire** : il compte comme absent.
- **Source** : décision du projet, pour tenir D-05 (écart vu le jour même)
- **Si elle n'est pas respectée** : code 12, la journée reste ouverte ; le compte rendu nomme chaque traitement en cause
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Deux traitements attendus, codes 0 et 0 | Fermeture |
| Limite acceptée | Un traitement a rendu 12, puis 4 à la relance | Fermeture |
| Première valeur refusée | Un traitement n'a pas tourné, ou son dernier passage a rendu 12 | Refus, son nom est écrit |
| À refaire | Le fichier des comptes est écrit, code 0, puis un compte est bloqué | Refus, son nom est écrit. Fermeture après un nouveau passage |

#### SOC-RG-06 — Date comptable d'une opération

- **Règle** : une opération porte la date comptable de la journée ouverte au moment où elle est enregistrée. Son heure réelle est conservée à part.
- **Source** : D-06 ; S2, art. 1031-4 (une période fermée ne reçoit plus d'écriture, et la date de survenance reste mentionnée)
- **Si elle n'est pas respectée** : code 12, l'opération n'est pas enregistrée
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Opération du mercredi 23/12 à 10 h, journée du 23/12 ouverte | Date comptable 23/12 |
| Limite acceptée | Opération du samedi 26/12 à 15 h, journée du 28/12 ouverte | Date comptable 28/12, heure réelle 26/12 15 h |
| Première valeur refusée | Opération datée du 23/12 après sa fermeture | Refus |

### Calendrier

#### SOC-RG-07 — Un calendrier sans trou

- **Règle** : le calendrier contient chaque jour, une seule fois, du premier au dernier, avec la mention ouvrable ou non. Les jours non ouvrables sont les samedis, les dimanches et les fermetures de T2 : 1er janvier, Vendredi saint, lundi de Pâques, 1er mai, 25 et 26 décembre. La Banque centrale européenne peut annoncer une fermeture exceptionnelle : un jour qui s'écarte de cette liste est donc possible, mais toujours signalé.
- **Source** : S1
- **Si elle n'est pas respectée** : jour manquant ou en double : code 12, le nouveau calendrier n'est pas chargé. Jour qui s'écarte de la liste : code 4, et l'écart est écrit dans le compte rendu lu par le valideur
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Jeudi 25/03/2027 | Ouvrable |
| Limite acceptée | Jour ouvrable après le 25/03/2027 | Mardi 30/03/2027 : le 26 est le Vendredi saint, le 29 le lundi de Pâques |
| Première valeur refusée | Calendrier où le 27/03/2027 manque | Refus de tout le calendrier |

#### SOC-RG-08 — Un calendrier assez long

- **Règle** : à l'ouverture d'une journée, le calendrier couvre au moins les 400 jours suivants. Ce nombre est le paramètre `CAL-JOURS-MINI`, compris entre 366 et 3 650. C'est plus que les 365 jours d'attente admis pour un virement à date future.
- **Source** : décision du projet ; 365 jours : `VirementSepa`, RG-16
- **Si elle n'est pas respectée** : alerte, code 4 ; la journée s'ouvre quand même
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Dernier jour connu dans 700 jours | Code 0 |
| Limite acceptée | Dernier jour connu dans 400 jours exactement | Code 0 |
| Première valeur refusée | Dernier jour connu dans 399 jours | Code 4, alerte |

#### SOC-RG-09 — Le passé du calendrier ne change pas

- **Règle** : on modifie seulement les jours qui suivent la date comptable ouverte. Avant la toute première ouverture, tout le calendrier peut être chargé.
- **Source** : décision du projet ; S2, art. 1031-3 et 1031-4 (enregistrements définitifs)
- **Si elle n'est pas respectée** : la modification entière est refusée, code 12
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Journée du 23/12/2026, on ferme le lundi 04/01/2027 | Accepté, écart signalé (code 4) |
| Limite acceptée | On ferme le 24/12/2026 | Accepté, écart signalé (code 4) |
| Première valeur refusée | On ferme le 23/12/2026 | Refus |

### Paramètres

#### SOC-RG-10 — Un paramètre a une date d'effet

- **Règle** : la valeur d'un paramètre pour une date comptable est celle dont la date d'effet est la plus récente, sans dépasser cette date.
- **Source** : décision du projet D-06 (rejeu possible)
- **Si elle n'est pas respectée** : aucune valeur en vigueur, code 12. Il n'y a jamais de valeur par défaut cachée
- **Exemples**, avec 30 en vigueur le 01/01/2026 et 60 le 24/12/2026 :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Date comptable 23/12/2026 | 30 |
| Limite acceptée | Date comptable 24/12/2026 | 60 |
| Première valeur refusée | Date comptable 31/12/2025 | Code 12, le paramètre est nommé |

#### SOC-RG-11 — Une valeur en vigueur ne change plus

- **Règle** : on ajoute une valeur dont la date d'effet suit la date comptable ouverte. Une valeur déjà entrée en vigueur n'est ni modifiée ni effacée. Une valeur future s'annule, et l'annulation laisse une trace. Avant la toute première ouverture, toute date d'effet est admise.
- **Source** : décision du projet ; S3, art. 85 (piste d'audit)
- **Si elle n'est pas respectée** : refus, code 12
- **Exemples**, journée ouverte du 23/12/2026 :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Nouvelle valeur au 01/01/2027 | Acceptée |
| Limite acceptée | Nouvelle valeur au 24/12/2026 | Acceptée |
| Première valeur refusée | Nouvelle valeur au 23/12/2026 | Refus |

#### SOC-RG-12 — Un paramètre respecte son type et ses bornes

- **Règle** : chaque paramètre déclare son type (nombre entier, montant, date, texte), son minimum et son maximum ou sa liste de valeurs. Une valeur est contrôlée avant d'être enregistrée.
- **Source** : décision du projet
- **Si elle n'est pas respectée** : refus, code 12
- **Exemples**, avec une durée entière de 1 à 999 :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | 30 | Accepté |
| Limite acceptée | 999 | Accepté |
| Première valeur refusée | 1000 | Refus |

### Références et rejeu

#### SOC-RG-13 — Une référence unique

- **Règle** : chaque opération reçoit une référence de 21 caractères : périmètre (3 lettres), date comptable (`AAAAMMJJ`), numéro d'ordre (10 chiffres, à partir de 1). Un numéro attribué ne sert plus jamais, même si l'opération est abandonnée : un trou est normal, un doublon est interdit. Une référence n'est communiquée qu'une fois l'opération validée dans la base. Avant la toute première ouverture, il n'y a pas de date comptable : la référence porte `00010101`.
- **Source** : décision du projet D-07
- **Si elle n'est pas respectée** : code 12, aucune opération n'est enregistrée
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Première opération `SOC` du 23/12/2026 | `SOC202612230000000001` |
| Limite acceptée | Numéro 9 999 999 999 | `SOC202612239999999999` |
| Première valeur refusée | Opération suivante du même jour | Code 12 : le compteur ne repart pas à zéro |

#### SOC-RG-14 — Une demande rejouée n'a pas de second effet

- **Règle** : deux demandes du même demandeur avec la même clé et le même contenu produisent une seule opération. La seconde reçoit la référence de la première.
- **Source** : décision du projet D-07
- **Si elle n'est pas respectée** : même clé avec un contenu différent : la demande est rejetée, la première opération ne change pas
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Clé `A1`, nouvelle | Une opération, une référence |
| Limite acceptée | Clé `A1`, même contenu, renvoyée après une coupure | Aucune opération de plus, même référence |
| Première valeur refusée | Clé `A1`, autre contenu | Rejet |

Les clés sont conservées aussi longtemps que les opérations. Une clé n'expire donc pas.

### Échanges entre périmètres

#### SOC-RG-15 — Un fichier complet ou refusé

- **Règle** : un fichier d'échange a un en-tête (contrat, version, émetteur, date comptable, numéro d'envoi) et une fin (nombre d'enregistrements, total des montants, à zéro si le fichier n'en porte pas). Le nombre et le total sont recalculés à la lecture et doivent être égaux.
- **Source** : décisions du projet D-10 et D-16
- **Si elle n'est pas respectée** : fichier refusé en entier. Code 12 s'il est abîmé ou coupé, code 16 si le nombre ou le total est faux
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | 3 enregistrements, fin annonçant 3 | Accepté |
| Limite acceptée | Aucun enregistrement, fin annonçant 0 | Accepté : un fichier vide mais complet |
| Première valeur refusée | 3 enregistrements, fin annonçant 4 | Code 16. Sans enregistrement de fin : code 12 |

#### SOC-RG-16 — Une version de contrat connue

- **Règle** : une version s'écrit `majeure.mineure`. Le lecteur accepte la version majeure qu'il connaît, quelle que soit la mineure. Une mineure ne fait que donner un sens à une zone de réserve ; tout autre changement crée une majeure.
- **Source** : décision du projet D-10
- **Si elle n'est pas respectée** : fichier refusé, code 12
- **Exemples**, avec un lecteur écrit pour la 1.0 :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Fichier 1.0 | Accepté |
| Limite acceptée | Fichier 1.3 | Accepté, la zone nouvelle est ignorée |
| Première valeur refusée | Fichier 2.0 | Refus |

#### SOC-RG-17 — Un envoi pris une seule fois, dans l'ordre

- **Règle** : pour un contrat et un émetteur, les numéros d'envoi commencent à 1 et se suivent sans trou. Un numéro déjà pris n'a pas de second effet.
- **Source** : décision du projet D-07
- **Si elle n'est pas respectée** : code 12 si un numéro manque, ou si un numéro déjà pris revient avec un autre contenu. À l'émission, un nouvel envoi n'est pas créé tant que le précédent n'est pas écrit : code 12
- **Exemples**, le dernier envoi pris étant le 7 :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Envoi 8 | Pris |
| Limite acceptée | Envoi 7, identique | Code 0, aucun effet |
| Première valeur refusée | Envoi 9 | Code 12 : l'envoi 8 manque |

### Traces et validation

#### SOC-RG-18 — Deux personnes pour une action sensible

- **Règle** : une action sensible est demandée par une personne et validée par une autre. Rien ne change avant la validation. Au moment de la validation, toutes les règles sont contrôlées une seconde fois : une date d'effet encore future à la demande peut être dépassée entre-temps. La fermeture quotidienne n'est pas une action sensible : elle est automatique et ne choisit rien.
- **Source** : décision du projet D-15
- **Si elle n'est pas respectée** : refus, code 12, et le refus est tracé
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Demande de `AGT001`, validation de `AGT002` | Appliquée |
| Limite acceptée | Demande de `AGT001`, pas encore validée | En attente, l'ancienne valeur s'applique |
| Première valeur refusée | Demande et validation de `AGT001` | Refus |

Limite : jusqu'à la phase 4, l'identité de l'agent est déclarée dans la demande, elle n'est pas authentifiée. La règle est donc démontrée, pas garantie contre la fraude.

#### SOC-RG-19 — Tout traitement laisse une trace

- **Règle** : chaque passage note son début, puis sa fin : traitement, version du programme, date comptable, heure réelle, code retour, nombre lu, nombre écrit. Le début est validé à part, pour survivre à une panne. Un début sans fin est un passage en échec.
- **Source** : S3, art. 85 ; décision du projet D-15
- **Si elle n'est pas respectée** : si la trace ne peut pas être écrite, le traitement s'arrête, code 12
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Passage réussi | Un début, une fin, code 0 |
| Limite acceptée | Panne, puis relance réussie | Premier passage sans fin ; second complet ; la journée peut fermer |
| Première valeur refusée | Base inaccessible au début | Code 12, aucun travail fait |

#### SOC-RG-20 — Une trace ne s'efface pas

- **Règle** : une trace s'ajoute. Le compte d'accès des programmes n'a pas le droit de la modifier ni de l'effacer. Une fin est un ajout, elle ne modifie pas le début.
- **Source** : D-04 ; S2, art. 1031-3 ; S3, art. 85
- **Si elle n'est pas respectée** : la base refuse, code 12
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | Ajout d'une trace | Accepté |
| Limite acceptée | Trace qui en corrige une autre, en la citant | Acceptée, les deux restent |
| Première valeur refusée | Modification ou effacement par un programme | Refus de la base |

### Montants

#### SOC-RG-21 — Montants exacts

- **Règle** : un montant a deux décimales, sa devise (`EUR`), et reste entre −9 999 999 999 999,99 et +9 999 999 999 999,99. Il est stocké et calculé en décimal.
- **Source** : décisions du projet D-08 et D-09
- **Si elle n'est pas respectée** : arrêt, code 12. Un montant n'est jamais tronqué
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | 0,10 + 0,20 | 0,30 exactement |
| Limite acceptée | 9 999 999 999 999,98 + 0,01 | 9 999 999 999 999,99 |
| Première valeur refusée | 9 999 999 999 999,99 + 0,01 | Code 12, aucun résultat écrit |

#### SOC-RG-22 — Un seul arrondi par défaut

- **Règle** : un calcul garde toutes ses décimales jusqu'au résultat, arrondi une seule fois, au centime le plus proche. Un demi-centime s'arrondit en s'éloignant de zéro. Une autre règle s'applique seulement si la spécification du périmètre l'écrit avec sa source.
- **Source** : décision du projet D-08
- **Si elle n'est pas respectée** : anomalie de programme, bloquée par les tests
- **Exemples** :

| Cas | Entrée | Résultat attendu |
| --- | --- | --- |
| Normal | 10,004 | 10,00 |
| Limite | 10,005 | 10,01 |
| Négatif | −10,005 | −10,01, et non −10,00 |

## 5. Données

Formats donnés en Db2 et en COBOL. Les noms des tables et des programmes sont fixés à l'étape de conception.

| Donnée | Format | Obligatoire | Propriétaire | Donnée personnelle |
| --- | --- | --- | --- | --- |
| Date comptable | `DATE` ; `PIC 9(8)` dans les fichiers | Oui | `SOC` | Non |
| État de la journée | Donné par la table où elle se trouve : ouverte ou fermées | Oui | `SOC` | Non |
| Jour du calendrier et mention ouvrable | `DATE`, `CHAR(1)` : `O` ou `N` | Oui | `SOC` | Non |
| Paramètre : code, date d'effet, valeur | `CHAR(16)`, `DATE`, `VARCHAR(50)` contrôlé selon le type | Oui | `SOC` | Non |
| Traitement attendu | `CHAR(8)`, avec date d'effet et date de fin | Oui | `SOC` | Non |
| Référence d'opération | `CHAR(21)` | Oui | Le périmètre qui la crée | Non |
| Clé de demande | `VARCHAR(35)` | Oui | Le périmètre qui la reçoit | Elle ne doit pas en contenir |
| Montant et devise | `DECIMAL(15,2)` ; `PIC S9(13)V9(2) COMP-3` ; `CHAR(3)` | Selon le cas | Le périmètre | Selon le cas |
| Trace d'un passage | Voir SOC-RG-19 | Oui | `SOC` | Non |
| Agent demandeur et agent valideur | `CHAR(6)`, identifiant fictif | Oui pour une action sensible | `SOC` | Oui, indirectement : l'identifiant désigne une personne |

**Conservation** : traces et actions sensibles, 10 ans après la fin de l'année. C'est la durée légale des documents comptables (S4), étendue aux traces qui les expliquent (décision du projet). Aucune purge n'est écrite dans ce lot : il n'y a rien à purger avant dix ans.

**Caractères** : un caractère occupe une seule position dans toute zone de texte, en base comme en fichier. Un caractère que la zone ne sait pas porter est refusé, jamais remplacé en silence.

## 6. Échanges avec les autres périmètres

| Sens | Avec | Contenu | Contrat et version |
| --- | --- | --- | --- |
| Sortie | Tous | Journée ouverte : date comptable, jour ouvrable précédent, jour ouvrable suivant | `JOURNEE` 1.0 |
| Sortie | Tous | Calendrier complet | `CALENDRIER` 1.0 |
| Entrée | Tous | Demande d'action sensible, puis sa validation | `DEMANDE` 1.0 |

Un périmètre lit la date comptable dans la base ou dans le fichier `JOURNEE`, jamais dans l'horloge. `VirementSepa` gardera son fichier de paramètres jusqu'à la phase 3 ; un adaptateur le remplira alors depuis `JOURNEE`. Son point ouvert « date de traitement fausse mais présente au calendrier » sera réglé à ce moment.

## 7. Écritures comptables

Aucune. Le socle ne déplace pas d'argent.

## 8. Pannes et reprise

| Panne | Comportement attendu | Reprise |
| --- | --- | --- |
| Relance du même jour | Aucune journée ne change d'état (SOC-RG-03) | Aucune |
| Arrêt en cours de traitement | Rien n'est validé à moitié (SOC-RG-04) | Relancer le même traitement, sans toucher aux données |
| Deux fermetures en même temps | Une seule agit ; l'autre rend 0 si la journée est déjà fermée, 12 si elle n'a pas pu attendre | Relancer |
| Fichier absent, vide ou tronqué | Code 12 (SOC-RG-15) : un fichier vide n'a ni en-tête ni fin | Redemander le fichier |
| Fichier `JOURNEE` perdu | La date en base fait foi | Relancer la fermeture : elle réécrit le fichier à l'identique |
| Base arrêtée ou connexion coupée | Code 12, transaction annulée | Rétablir la base, relancer |
| Verrou ou interblocage dans la base | Code 12, transaction annulée | Relancer |
| Disque plein pendant l'écriture | Code 12, le fichier incomplet n'est jamais visible sous son nom définitif | Libérer de la place, relancer |
| Structure de la base différente de celle du programme | Code 12 dès le démarrage | Installer les versions qui vont ensemble |

## 9. Volumes et délais

Objectifs du projet, mesurés sur le poste de développement :

| Élément | Volume prévu | Délai |
| --- | --- | --- |
| Fermeture et ouverture d'une journée | 1 par jour ouvrable | Moins de 10 secondes |
| Calendrier | 4 000 jours, environ 11 ans | Chargement en moins de 10 secondes |
| Traces | 1 000 par jour | — |
| Semaines simulées | 60 journées de suite | Moins de 5 minutes dans la CI |

## 10. Questions ouvertes

Aucune. Les choix suivants ont été validés le 23/12/2026 : ce sont des décisions.

| Décision | Pourquoi | Possibilité écartée |
| --- | --- | --- |
| La date comptable est toujours un jour ouvrable. Une opération du week-end prend la date du jour ouvrable suivant | Une seule journée ouverte, comme le règlement entre banques | Une journée par jour civil : plus de fermetures, des journées sans règlement |
| La journée ne ferme pas s'il manque un traitement (SOC-RG-05) | Un oubli se voit le soir même | Fermer avec une alerte : l'oubli passe |
| Arrondi au plus proche, demi-centime en s'éloignant de zéro | Même règle pour les débits et les crédits, et c'est l'effet de `ROUNDED` en COBOL | Arrondi au pair le plus proche |
| Pas d'authentification avant la phase 4 | Les droits forment un lot à part | Avancer une partie de `FIL` |

## 11. Critères d'acceptation

- [x] Chaque règle a une source et trois exemples
- [x] Les écritures sont équilibrées : sans objet dans ce lot
- [x] Les pannes de la section 8 ont un comportement défini, et chacune est provoquée par un test
- [x] La section 10 est vide de toute question
- [x] 60 journées simulées de suite, fêtes de fin d'année et de Pâques comprises, sans intervention
- [x] La preuve technique de la section 13 est faite

Vérifiés le 24/12/2026 sur le poste et en conteneur. La CI de GitHub les rejoue à chaque PR, avec Db2 et GnuCOBOL. z/OS reste hors de cette preuve. Détail dans la conception, section 11.

## 12. Normes communes

Elles s'appliquent à tous les périmètres. Elles reprennent les normes de `VirementSepa`, qui ont fait leurs preuves, et les complètent.

### Reprises sans changement

- Noms de composants : type (2) + application (3) + objet (3). `PG` programme principal, `SP` sous-programme, `CP` copie, `UT` test unitaire, `PS` procédure stockée Db2. La conception ajoute `DA` accès aux données, `TB` table, `TR` déclencheur, `SQ` séquence.
- Règles de maintenabilité, de robustesse et de portabilité du COBOL et du JCL.
- Livraison : une branche courte, une PR, une CI verte, une étiquette, la recette, puis la production après approbation.
- Aucun test sans règle ni raison technique : le contrôle automatique est repris tel quel.

### Reconnaître l'origine d'une donnée au premier coup d'œil

Le préfixe dit où la donnée est déclarée.

| Préfixe | Origine | Durée de vie |
| --- | --- | --- |
| `W-` | `WORKING-STORAGE` du programme | Garde sa valeur d'un appel à l'autre |
| `L-` | `LOCAL-STORAGE` du programme | Remise à sa valeur initiale à chaque appel |
| `F-` et `FS-` | Fichier, et son code d'état | Le fichier |
| `H-` | Variable échangée avec la base (variable hôte) | Le programme |
| `IX-` | Indice de table | La table |
| 3 lettres ou plus, propres à une seule copie | Copie : interface, enregistrement ou table | Selon l'endroit où elle est incluse |

1. Le préfixe d'une copie est unique dans toute la banque. Un registre dans le dépôt en tient la liste.
2. Un programme ne déclare jamais une donnée avec le préfixe d'une copie.
3. Un sous-programme met ses variables de travail en `LOCAL-STORAGE` : un appel ne peut pas hériter de l'appel précédent. La `WORKING-STORAGE` y est réservée aux constantes et aux tables fixes.
4. Un programme principal utilise la `WORKING-STORAGE` : il n'est chargé qu'une fois.
5. Les variables `H-` vont dans la section que le précompilateur Db2 accepte. Si c'est la `WORKING-STORAGE`, le sous-programme les initialise à chaque appel.
6. Un test automatique contrôle les règles 1 à 5.

`VirementSepa` respecte déjà les préfixes `W-`, `L-` et `FS-`. Relevé du 23/12/2026, deux écarts à corriger quand ce projet sera repris en phase 3 :

- `SPVIRIBA` déclare lui-même `VIB-ALPHABET` et `VIB-ALPHABET-MIN` avec le préfixe d'une copie ;
- `CPVIRIBA` et `CPVIRIBT` partagent le préfixe `VIB-`.

### Base de données

1. SQL limité au sous-ensemble commun à Db2 pour z/OS et à Db2 LUW, décrit par IBM (S5).
2. Les ordres SQL sont dans des sous-programmes d'accès, sans aucune règle de gestion. Les règles restent dans des sous-programmes sans SQL, compilés par les deux compilateurs.
3. Le résultat de chaque ordre SQL est contrôlé. « Aucune ligne » est un cas prévu ; toute erreur annule la transaction et rend 12.
4. Les colonnes sont nommées dans chaque `SELECT` et chaque `INSERT`. Pas de `SELECT *`.
5. Les contraintes (clé, valeurs admises, lien entre tables) sont aussi dans la base : elle est la seconde barrière.
6. Un compte d'accès par périmètre, avec le droit d'écrire dans ses seules tables (D-01).
7. Une structure de base évolue par des scripts numérotés, appliqués une seule fois et dans l'ordre.

## 13. Preuve technique attendue

Le traitement de fermeture passe par toute la chaîne. Un essai jetable, avant la conception, dit laquelle de ces deux voies est possible.

| Élément | Voie visée | Voie de repli, si l'essai échoue |
| --- | --- | --- |
| Règles sans SQL | GnuCOBOL et Visual COBOL, sans avertissement, mêmes résultats | Aucune : c'est exigé |
| Accès à la base sur le poste | Visual COBOL et Db2 12.1 LUW, déjà installés | Aucune : sans elle, le lot s'arrête et le cadrage est revu |
| Accès à la base dans la CI | Db2 Community en conteneur et GnuCOBOL | Accès testés sur le poste seulement, avant chaque version ; la CI teste les règles avec une base simulée. L'écart est écrit dans la release |

Pourquoi un essai : IBM ne cite pas GnuCOBOL parmi les compilateurs pris en charge par Db2 LUW. Une demande en ce sens est à l'étude (S6). La liste lue pour Db2 11.5 cite Visual COBOL 5 et suivants (S7). **La liste de la 12.1 n'a pas pu être lue.**

### Résultat de l'essai du 23/12/2026

Db2 12.1.4 Community sur le poste, compte administrateur, base d'essai `SOCESSAI` supprimée ensuite.

| Vérification | Résultat |
| --- | --- |
| Précompilation Db2 pour Micro Focus, puis Visual COBOL 11 en 64 bits | Aucune erreur, programme exécuté |
| 9 999 999 999 999,99 écrit puis relu | Identique |
| 9 999 999 999 999,99 + 0,01 | Refusé par Db2 (−413), rien n'est tronqué |
| Doublon de référence, ligne absente, 30 février | −803, +100 et −181 : trois cas bien distincts |
| `ROLLBACK` après un ajout | La ligne ajoutée disparaît |
| `é`, `à` et `€` dans une base en ISO 8859-15 | Une position chacun, relus à l'identique |
| Variables `H-` en `LOCAL-STORAGE` | Acceptées ; 100 appels à deux profondeurs différentes, aucun résultat faux |
| Code produit par Db2, compilé par GnuCOBOL 3.1.2 | Accepté avec `-std=ibm` (deux avertissements), refusé avec `-std=ibm-strict` |
| GnuCOBOL exécuté avec Db2 | **Fonctionne** (essai du 24/12/2026, GnuCOBOL 3.1.2 et Db2 12.1.4 en conteneurs), avec la cible `IBMCOB` du précompilateur et `-std=ibm-strict`. Détail dans la conception, section 11 |

Conséquences :

1. La voie visée sur le poste est retenue.
2. Les variables `H-` vont en `LOCAL-STORAGE`, comme les autres variables d'un sous-programme.
3. La base est créée en ISO 8859-15, jamais en UTF-8 : en UTF-8, un caractère accentué occupe plusieurs positions. `CBSDEV` est en UTF-8.
4. Le mode strict de GnuCOBOL s'applique au code que nous écrivons, pas à celui que Db2 produit (exception prévue par D-13).
5. Sous Db2 LUW, un compte d'accès est un compte Windows. La façon de protéger les traces (SOC-RG-20) sera choisie et essayée à la conception.

## 14. Exigences transmises aux phases suivantes

Elles viennent de travaux déjà faits. Elles sont notées ici pour ne pas être perdues ; elles seront spécifiées dans leur phase.

| Phase | Exigence | Origine |
| --- | --- | --- |
| 1. `REF` | Type de client : consommateur, micro-entreprise, entreprise | Vérification du bénéficiaire |
| 1. `REF` | Renonciation datée d'un client à la vérification pour ses remises de fichiers | Même analyse |
| 1. `REF` | Noms de tous les titulaires d'un compte, et noms commerciaux | Même analyse |
| 1. `REF` | Identifiant de compte distinct de l'IBAN. `CBS` prend l'IBAN pour clé : à ne pas reprendre | D-02 |
| 1. `REF` | Nom et adresse complets, au format des virements : `MouvementBancaire` coupe le nom à 30 caractères | `VirementSepa`, RG-11 et RG-17 |
| 2. `CGE` | Deux comptes au moins par écriture, total des débits égal à celui des crédits | S2, art. 1031-1 |
| 2. `CGE` | Origine, contenu, imputation et pièce justificative de chaque écriture | S2, art. 1032-1 |
| 2. `CGE` | Clôture qui fige la période ; une opération tardive va au premier jour non clôturé, avec sa date réelle | S2, art. 1031-4 |
| 2. `CGE` | Plan de comptes propre aux banques, à lire dans le règlement comptable du secteur | À vérifier en phase 2 |
| 3. `VIR` | Preuve de l'autorisation du client, et contrat pour les remises signées d'avance | Vérification du bénéficiaire |
| 3. `VIR` | Date comptable lue dans le contrat `JOURNEE` | SOC-RG-06 |

## 15. Sources

| N° | Texte | Lecture du 23/12/2026 |
| --- | --- | --- |
| S1 | Calendrier de T2, Banque centrale européenne : [jours de fermeture](https://www.ecb.europa.eu/ecb/contacts/working-hours/html/index.en.html) | Dates 2026 à 2028 lues par la recherche documentaire. Calcul déjà en service dans `VirementSepa` |
| S2 | Plan comptable général, règlement ANC n° 2014-03, version au 01/01/2025, art. 1031-1 à 1032-2 : [recueil de l'ANC](https://www.anc.gouv.fr/files/anc/files/1_Normes_fran%C3%A7aises/Reglements/Recueils/PCG_Janvier2025/Recueil-NF-Janvier-2025.pdf) | Articles lus dans le texte officiel |
| S3 | Arrêté du 3 novembre 2014 sur le contrôle interne des banques, [art. 85](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000029703032/) : reconstituer les opérations dans l'ordre, remonter à la pièce d'origine, expliquer l'évolution des soldes | Lu dans le Journal officiel du 5 novembre 2014. L'arrêté a été modifié depuis ; la version en vigueur de cet article n'a pas pu être lue |
| S4 | Code de commerce, art. L123-22 : dix ans pour les documents comptables | Repris de `VirementSepa`, ADR 0011 |
| S5 | IBM, [SQL Reference for Cross-Platform Development](https://www.ibm.com/support/pages/sql-reference-cross-platform-development-version-7), version 7 | Portée lue : Db2 13 pour z/OS et Db2 11.5 LUW. Pas d'édition trouvée pour la 12.1 |
| S6 | IBM Ideas, [demande DB24LUW-I-2130](https://ibm-data-and-ai.ideas.ibm.com/ideas/DB24LUW-I-2130) | Lue : à l'étude |
| S7 | IBM, [compilateurs COBOL pris en charge](https://www.ibm.com/support/knowledgecenter/en/SSEPGG_11.5.0/com.ibm.db2.luw.apdv.gs.doc/doc/r0023470.html), Db2 11.5 | Lue |

## 16. Précisions de la version 1.1

La conception a montré que ces points étaient incomplets ou contradictoires.

| Règle | Avant | Maintenant |
| --- | --- | --- |
| SOC-RG-07 | La liste des jours fermés était figée | Une fermeture exceptionnelle est possible, et signalée au valideur |
| SOC-RG-08 | 400 jours, écrit dans la règle | Même valeur, portée par un paramètre borné |
| SOC-RG-09 | L'exemple changeait le 02/01/2027, un samedi, sans dire en quoi | L'exemple ferme un lundi |
| SOC-RG-13 | Rien avant la première ouverture | La référence porte `00010101` |
| SOC-RG-17 | Rien sur l'émission | Pas de nouvel envoi tant que le précédent n'est pas écrit |
| SOC-RG-18 | Rien sur le temps écoulé entre demande et validation | Les règles sont contrôlées deux fois |
| Section 5 | L'état de la journée était une colonne | Il est donné par la table |

## 17. Précision de la version 1.2

| Règle | Avant | Maintenant |
| --- | --- | --- |
| SOC-RG-05 | Un passage réussi le restait jusqu'à la fermeture | Un passage dont le résultat est devenu faux est à refaire, et compte comme absent |
