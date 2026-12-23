# language: fr
# Exemples de la spécification du socle : ce que SPSOCCLO et SPSOCSEN décident.
# L'effet dans la base sera ajouté avec PGSOCFER et PGSOCACT, étapes 5 et 6.
Fonctionnalité: Fermeture et ouverture d'une journée

  @SOC-RG-01 @SOC-RG-03
  Plan du scénario: Quelle journée peut-on fermer
    Quand la journée du <ouverte> est ouverte et qu'on demande de fermer le <demandée>, <passé>
    Alors le compte rendu est <rc> et le code retour <code>

    Exemples:
      | ouverte    | demandée   | passé       | rc | code |
      | 23/12/2026 | 23/12/2026 | non fermé   | 00 | 00   |
      | 24/12/2026 | 23/12/2026 | déjà fermé  | 91 | 00   |
      | 23/12/2026 | 24/12/2026 | non fermé   | 95 | 12   |

  @SOC-RG-01
  Plan du scénario: Première ouverture de la banque
    Quand on ouvre la banque le 24/12/2026, jour ouvrable, alors qu'elle est <état>
    Alors le compte rendu est <rc>

    Exemples:
      | état    | rc |
      | neuve   | 00 |
      | ouverte | 56 |

  @SOC-RG-05
  Plan du scénario: Traitements attendus
    Quand on ferme la journée avec <n> traitement(s) en cause
    Alors le compte rendu est <rc> et le code retour <code>

    Exemples:
      | n | rc | code |
      | 0 | 00 | 00   |
      | 1 | 96 | 12   |

  @SOC-RG-02
  Scénario: Fermeture du dernier jour ouvrable du calendrier
    Quand on ferme la journée sans jour ouvrable suivant
    Alors le compte rendu est 98 et le code retour 12

  @SOC-RG-08
  Plan du scénario: Longueur du calendrier
    Quand on ferme la journée avec un calendrier connu pour <jours> jours
    Alors le compte rendu est <rc> et le code retour <code>

    Exemples:
      | jours | rc | code |
      | 700   | 00 | 00   |
      | 400   | 00 | 00   |
      | 399   | 92 | 04   |

  @SOC-RG-17
  Scénario: Le dernier envoi n'est pas encore écrit
    Quand on ferme la journée alors que le dernier envoi n'est pas écrit
    Alors le compte rendu est 97 et le code retour 12
