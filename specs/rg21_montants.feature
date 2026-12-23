# language: fr
Fonctionnalité: Montants en euros

  @SOC-RG-21
  Plan du scénario: Somme exacte
    Quand on additionne <a> et <b>
    Alors le compte rendu est <rc> et le montant <résultat>

    Exemples:
      | a                | b    | rc | résultat         |
      | 0,10             | 0,20 | 00 | 0,30             |
      | 9999999999999,98 | 0,01 | 00 | 9999999999999,99 |
      | 9999999999999,99 | 0,01 | 31 | 0,00             |

  @SOC-RG-22
  Plan du scénario: Arrondi au centime
    Quand on arrondit <calcul>
    Alors le compte rendu est 00 et le montant <résultat>

    Exemples:
      | calcul  | résultat |
      | 10,004  | 10,00    |
      | 10,005  | 10,01    |
      | -10,005 | -10,01   |
