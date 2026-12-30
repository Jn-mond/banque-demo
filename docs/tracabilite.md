# Matrice de traçabilité règles ↔ tests

Générée par `tools/tracabilite.py`.

| Règle | Libellé | Statut | COBOL | Python | Gherkin |
| --- | --- | --- | --- | --- | --- |
| SOC-RG-01 | Une seule journée ouverte | en_cours | — | test_acces.py, test_actions.py, test_base.py, test_journee.py, test_pgsocact.py, test_pgsocfer.py, test_simultaneite.py | rg01_journee.feature |
| SOC-RG-02 | La date suivante est calculée, jamais saisie | en_cours | — | test_acces.py, test_actions.py, test_base.py, test_journee.py, test_pgsocact.py, test_pgsocfer.py, test_simultaneite.py, test_soixante_journees.py | rg01_journee.feature |
| SOC-RG-03 | Fermer deux fois ne fait rien de plus | en_cours | — | test_acces.py, test_base.py, test_journee.py, test_pgsocfer.py, test_simultaneite.py, test_soixante_journees.py | rg01_journee.feature |
| SOC-RG-04 | Fermeture et ouverture ensemble | en_cours | — | test_acces.py, test_base.py, test_pgsocact.py, test_pgsocfer.py, test_simultaneite.py | — |
| SOC-RG-05 | Pas de fermeture tant qu'un traitement manque | en_cours | — | test_acces.py, test_actions.py, test_base.py, test_journee.py, test_pgsocact.py, test_pgsocfer.py, test_soixante_journees.py | rg01_journee.feature |
| SOC-RG-06 | Date comptable d'une opération | en_cours | — | test_acces.py | — |
| SOC-RG-07 | Un calendrier sans trou | en_cours | UTSOCDAT.cbl, UTSOCFET.cbl | test_acces.py, test_base.py, test_dates.py, test_pgsocact.py, test_pgsocfer.py, test_soixante_journees.py | rg07_calendrier.feature |
| SOC-RG-08 | Un calendrier assez long | en_cours | — | test_acces.py, test_base.py, test_journee.py, test_pgsocact.py, test_pgsocfer.py | rg01_journee.feature |
| SOC-RG-09 | Le passé du calendrier ne change pas | en_cours | — | test_acces.py, test_actions.py, test_base.py, test_pgsocact.py, test_pgsocfer.py, test_simultaneite.py | rg09_actions.feature |
| SOC-RG-10 | Un paramètre a une date d'effet | en_cours | — | test_acces.py, test_base.py, test_pgsocact.py | — |
| SOC-RG-11 | Une valeur en vigueur ne change plus | en_cours | — | test_acces.py, test_actions.py, test_base.py, test_pgsocact.py | rg09_actions.feature |
| SOC-RG-12 | Un paramètre respecte son type et ses bornes | en_cours | — | test_acces.py, test_base.py, test_parametres.py, test_pgsocact.py | rg12_parametres.feature |
| SOC-RG-13 | Une référence unique | en_cours | — | test_acces.py, test_base.py, test_pgsocact.py | — |
| SOC-RG-14 | Une demande rejouée n'a pas de second effet | en_cours | — | test_acces.py, test_base.py, test_pgsocact.py | — |
| SOC-RG-15 | Un fichier complet ou refusé | en_cours | UTSOCCTR.cbl | test_echanges.py, test_pgsocact.py | rg15_echanges.feature |
| SOC-RG-16 | Une version de contrat connue | en_cours | — | test_echanges.py, test_pgsocact.py | rg15_echanges.feature |
| SOC-RG-17 | Un envoi pris une seule fois, dans l'ordre | en_cours | — | test_acces.py, test_base.py, test_journee.py, test_pgsocact.py, test_pgsocfer.py, test_simultaneite.py, test_soixante_journees.py | rg01_journee.feature |
| SOC-RG-18 | Deux personnes pour une action sensible | en_cours | — | test_acces.py, test_actions.py, test_base.py, test_pgsocact.py | rg09_actions.feature |
| SOC-RG-19 | Tout traitement laisse une trace | en_cours | — | test_acces.py, test_base.py, test_pgsocact.py, test_pgsocfer.py, test_simultaneite.py | — |
| SOC-RG-20 | Une trace ne s'efface pas | en_cours | — | test_acces.py, test_base.py | — |
| SOC-RG-21 | Montants exacts | en_cours | UTSOCMNT.cbl | test_montants.py | rg21_montants.feature |
| SOC-RG-22 | Un seul arrondi par défaut | en_cours | UTSOCMNT.cbl | test_montants.py | rg21_montants.feature |
| REF-RG-01 | Un numéro stable, sans signification | a_faire | — | — | — |
| REF-RG-02 | Identité complète d'une personne physique | en_cours | — | test_personnes.py | ref_personnes.feature |
| REF-RG-03 | Identité complète d'une société | en_cours | — | test_personnes.py | ref_personnes.feature |
| REF-RG-04 | Majorité | en_cours | — | test_comptes.py, test_personnes.py | ref_personnes.feature |
| REF-RG-05 | Un justificatif valable | en_cours | — | test_personnes.py | ref_personnes.feature |
| REF-RG-06 | Rien sans identité vérifiée | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-07 | Qui engage et qui contrôle une société | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-08 | Une personne n'est enregistrée qu'une fois | en_cours | — | test_personnes.py | ref_personnes.feature |
| REF-RG-09 | Type de client | en_cours | — | test_personnes.py | ref_personnes.feature |
| REF-RG-10 | Nom et adresse, jamais coupés | en_cours | — | test_personnes.py | ref_personnes.feature |
| REF-RG-11 | Une modification garde l'ancienne valeur | a_faire | — | — | — |
| REF-RG-12 | L'IBAN est calculé et ne sert qu'une fois | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-13 | Ouverture | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-14 | Compte joint | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-15 | Le compte joint devient indivis si un titulaire le dénonce | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-16 | États d'un compte | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-17 | Donner un mandat | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-18 | Fin d'un mandat | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-19 | Un blocage a une cause | a_faire | — | — | — |
| REF-RG-20 | Bloquer vite, débloquer à deux | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-21 | Décès d'une personne | a_faire | — | — | — |
| REF-RG-22 | Clôture demandée par le client | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-23 | Clôture décidée par la banque | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-24 | Conditions pour clore | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-25 | Un compte clos l'est pour toujours | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-26 | Une seule réponse sur l'usage d'un compte | a_faire | — | — | — |
| REF-RG-27 | Renoncer à la vérification du bénéficiaire | a_faire | — | — | — |
| REF-RG-28 | Les noms qui désignent le titulaire | a_faire | — | — | — |
| REF-RG-29 | Ce qui devra être déclaré à FICOBA | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-30 | Deux personnes, sauf pour protéger | en_cours | — | test_comptes.py | ref_comptes.feature |
| REF-RG-31 | Une demande, une référence, une trace | en_cours | — | test_comptes.py | ref_comptes.feature |
