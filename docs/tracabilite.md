# Matrice de traçabilité règles ↔ tests

Générée par `tools/tracabilite.py`.

| Règle | Libellé | Statut | COBOL | Python | Gherkin |
| --- | --- | --- | --- | --- | --- |
| SOC-RG-01 | Une seule journée ouverte | a_faire | — | — | — |
| SOC-RG-02 | La date suivante est calculée, jamais saisie | a_faire | — | — | — |
| SOC-RG-03 | Fermer deux fois ne fait rien de plus | a_faire | — | — | — |
| SOC-RG-04 | Fermeture et ouverture ensemble | a_faire | — | — | — |
| SOC-RG-05 | Pas de fermeture tant qu'un traitement manque | a_faire | — | — | — |
| SOC-RG-06 | Date comptable d'une opération | a_faire | — | — | — |
| SOC-RG-07 | Un calendrier sans trou | en_cours | UTSOCDAT.cbl, UTSOCFET.cbl | test_dates.py | rg07_calendrier.feature |
| SOC-RG-08 | Un calendrier assez long | a_faire | — | — | — |
| SOC-RG-09 | Le passé du calendrier ne change pas | a_faire | — | — | — |
| SOC-RG-10 | Un paramètre a une date d'effet | a_faire | — | — | — |
| SOC-RG-11 | Une valeur en vigueur ne change plus | a_faire | — | — | — |
| SOC-RG-12 | Un paramètre respecte son type et ses bornes | a_faire | — | — | — |
| SOC-RG-13 | Une référence unique | a_faire | — | — | — |
| SOC-RG-14 | Une demande rejouée n'a pas de second effet | a_faire | — | — | — |
| SOC-RG-15 | Un fichier complet ou refusé | a_faire | — | — | — |
| SOC-RG-16 | Une version de contrat connue | a_faire | — | — | — |
| SOC-RG-17 | Un envoi pris une seule fois, dans l'ordre | a_faire | — | — | — |
| SOC-RG-18 | Deux personnes pour une action sensible | a_faire | — | — | — |
| SOC-RG-19 | Tout traitement laisse une trace | a_faire | — | — | — |
| SOC-RG-20 | Une trace ne s'efface pas | a_faire | — | — | — |
| SOC-RG-21 | Montants exacts | a_faire | — | — | — |
| SOC-RG-22 | Un seul arrondi par défaut | a_faire | — | — | — |
