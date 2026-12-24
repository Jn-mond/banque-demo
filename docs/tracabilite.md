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
