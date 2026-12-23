# language: fr
# Exemples de la spécification du socle : ce que SPSOCSEN décide.
Fonctionnalité: Actions sensibles, journée du 23/12/2026 ouverte

  @SOC-RG-09
  Plan du scénario: Fermer un jour du calendrier
    Quand on demande de fermer le <jour> au calendrier
    Alors le compte rendu est <rc>

    Exemples:
      | jour       | rc |
      | 04/01/2027 | 00 |
      | 24/12/2026 | 00 |
      | 23/12/2026 | 50 |

  @SOC-RG-11
  Plan du scénario: Nouvelle valeur d'un paramètre
    Quand on demande une nouvelle valeur au <jour>
    Alors le compte rendu est <rc>

    Exemples:
      | jour       | rc |
      | 01/01/2027 | 00 |
      | 24/12/2026 | 00 |
      | 23/12/2026 | 50 |

  @SOC-RG-18
  Plan du scénario: Deux personnes
    Quand <demandeur> demande une action et <valideur> la valide
    Alors le compte rendu est <rc>

    Exemples:
      | demandeur | valideur | rc |
      | AGT001    | AGT002   | 00 |
      | AGT001    | AGT001   | 46 |
