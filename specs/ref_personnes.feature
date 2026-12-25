# language: fr
Fonctionnalité: Référentiel, règles des personnes
  La journée ouverte est celle du 23/12/2026.

  @REF-RG-02
  Plan du scénario: Identité d'une personne physique
    Quand on contrôle une personne née le <naissance> à <commune>, <pays>
    Alors le motif est <motif>

    Exemples:
      | naissance  | commune | pays | motif |
      | 29/02/1988 | Lyon    | FR   | 0000  |
      | 14/07/1990 | Dakar   | SN   | 0000  |
      | 29/02/1987 | Lyon    | FR   | 0202  |

  @REF-RG-03
  Plan du scénario: SIREN d'une société
    Quand on contrôle une société de SIREN <siren>
    Alors le motif est <motif>

    Exemples:
      | siren     | motif |
      | 999999907 | 0000  |
      | 999999915 | 0000  |
      | 999999908 | 0302  |

  @REF-RG-04
  Plan du scénario: Majorité
    Quand on demande si une personne née le <naissance> est majeure le <jour>
    Alors le motif est <motif>

    Exemples:
      | naissance  | jour       | motif |
      | 14/07/1990 | 23/12/2026 | 0000  |
      | 23/12/2008 | 23/12/2026 | 0000  |
      | 24/12/2008 | 23/12/2026 | 0401  |

    Exemples: Née un 29 février
      | naissance  | jour       | motif |
      | 29/02/2008 | 28/02/2026 | 0401  |
      | 29/02/2008 | 01/03/2026 | 0000  |

  @REF-RG-05
  Plan du scénario: Justificatif
    Quand on vérifie <piece> du <jour>
    Alors le motif est <motif>

    Exemples:
      | piece       | jour       | motif |
      | un passeport | 10/05/2031 | 0000  |
      | une carte   | 23/12/2026 | 0000  |
      | un extrait  | 24/09/2026 | 0000  |
      | une carte   | 22/12/2026 | 0501  |
      | un extrait  | 23/09/2026 | 0502  |

  @REF-RG-08
  Plan du scénario: Une même personne
    Étant donné que LEFÈVRE Anne-Marie, née le 14/07/1990 à Lyon, est connue
    Quand on compare <nom>, <prenoms>, née le <naissance> à Lyon
    Alors c'est <verdict>

    Exemples:
      | nom     | prenoms    | naissance  | verdict            |
      | LEFÈVRE | Anne-Marie | 15/07/1990 | une autre personne |
      | Lefevre | Anne Marie | 14/07/1990 | la même personne   |

  @REF-RG-09
  Scénario: Une personne sans SIREN est consommateur
    Quand une personne sans SIREN se déclare "C"
    Alors le motif est 0000

  @REF-RG-09
  Plan du scénario: Une société est une microentreprise
    Quand une société de <effectif> personnes et <affaires> euros se déclare "M"
    Alors le motif est <motif>

    Exemples:
      | effectif | affaires   | motif |
      | 9        | 2000000.00 | 0000  |
      | 10       | 2000000.00 | 0903  |

  @REF-RG-10
  Plan du scénario: Nom jamais coupé
    Quand on contrôle un nom de <longueur> caractères
    Alors le motif est <motif>

    Exemples:
      | longueur | motif |
      | 70       | 0000  |
      | 71       | 1001  |

  @REF-RG-10
  Plan du scénario: Caractères admis
    Quand on contrôle la dénomination "<nom>"
    Alors le motif est <motif>

    Exemples:
      | nom                                | motif |
      | Société Générale d'Œuvres du Rhône | 0000  |
      | Łukasz                             | 1002  |
