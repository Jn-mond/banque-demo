# language: fr
@SOC-RG-12
Fonctionnalité: Type et bornes d'un paramètre

  Plan du scénario: Durée entière de 1 à 999
    Quand on propose la durée <valeur>
    Alors le compte rendu est <rc>

    Exemples:
      | valeur | rc |
      | 30     | 00 |
      | 999    | 00 |
      | 1000   | 75 |
