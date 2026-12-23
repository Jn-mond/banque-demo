# language: fr
Fonctionnalité: Lecture d'un fichier d'échange par un lecteur de la version 1.0

  @SOC-RG-15
  Plan du scénario: Nombre d'enregistrements
    Quand on lit un fichier de <lus> enregistrement(s) dont la fin annonce <annoncés>
    Alors le compte rendu est <rc> et le code retour <code>

    Exemples:
      | lus | annoncés | rc | code |
      | 3   | 3        | 00 | 00   |
      | 0   | 0        | 00 | 00   |
      | 3   | 4        | 88 | 16   |

  @SOC-RG-15
  Scénario: Fichier coupé
    Quand on lit un fichier sans enregistrement de fin
    Alors le compte rendu est 86 et le code retour 12

  @SOC-RG-16
  Plan du scénario: Version du contrat
    Quand on lit un fichier de version <version>
    Alors le compte rendu est <rc> et le code retour <code>

    Exemples:
      | version | rc | code |
      | 01.00   | 00 | 00   |
      | 01.03   | 00 | 00   |
      | 02.00   | 84 | 12   |
