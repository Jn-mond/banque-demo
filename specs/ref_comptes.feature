# language: fr
Fonctionnalité: Référentiel, règles des comptes et des demandes
  La journée ouverte est celle du 23/12/2026.

  @REF-RG-06
  Plan du scénario: Rien sans identité vérifiée
    Quand on ouvre un compte <forme> pour <titulaires>
    Alors le motif est <motif>

    Exemples:
      | forme      | titulaires                                | motif |
      | individuel | une personne vérifiée                     | 0000  |
      | joint      | deux personnes vérifiées                  | 0000  |
      | joint      | une personne vérifiée et une non vérifiée | 0601  |

  @REF-RG-07
  Plan du scénario: Un associé d'une société
    Quand un associé à <taux> % est déclaré au titre du capital
    Alors le motif est <motif>

    Exemples:
      | taux  | motif |
      | 60.00 | 0000  |
      | 25.01 | 0000  |
      | 25.00 | 0703  |

  @REF-RG-07
  Plan du scénario: Ouverture pour une société
    Quand on ouvre un compte individuel pour une société avec <representants> représentant et <beneficiaires> bénéficiaire
    Alors le motif est <motif>

    Exemples:
      | representants | beneficiaires | motif |
      | 1             | 1             | 0000  |
      | 0             | 1             | 0701  |
      | 1             | 0             | 0702  |

  @REF-RG-12
  Plan du scénario: IBAN
    Quand on calcule l'IBAN du compte d'ordre <ordre>
    Alors l'IBAN est <iban>

    Exemples:
      | ordre       | iban                        |
      | 1           | FR7699903000010000000000123 |
      | 99999999999 | FR7699903000019999999999914 |

  @REF-RG-13
  Plan du scénario: Convention
    Quand on ouvre un compte avec une convention du <jour>
    Alors le motif est <motif>

    Exemples:
      | jour       | motif |
      | 21/12/2026 | 0000  |
      | 23/12/2026 | 0000  |
      | 24/12/2026 | 1301  |

  @REF-RG-14
  Plan du scénario: Compte joint
    Quand on ouvre un compte <forme> pour <titulaires>
    Alors le motif est <motif>

    Exemples:
      | forme | titulaires                 | motif |
      | joint | deux personnes vérifiées   | 0000  |
      | joint | quatre personnes           | 0000  |
      | joint | cinq personnes             | 1401  |
      | joint | deux fois la même personne | 1402  |

  @REF-RG-15
  Plan du scénario: Dénoncer un compte joint
    Quand <qui> dénonce un compte <forme>
    Alors le motif est <motif>
    Et le compte est "<ensuite>"

    Exemples:
      | qui           | forme   | motif | ensuite         |
      | un titulaire  | joint   | 0000  | ouvert, indivis |
      | un titulaire  | indivis | 0000  | ouvert, indivis |
      | un mandataire | joint   | 1501  | inchangé        |

  @REF-RG-16
  Plan du scénario: États d'un compte
    Quand on demande de <action> un compte <etat>
    Alors le motif est <motif>
    Et le compte est "<ensuite>"

    Exemples:
      | action             | etat       | motif | ensuite           |
      | clôturer           | ouvert     | 0000  | en clôture, joint |
      | retirer la clôture | en clôture | 0000  | ouvert, joint     |
      | clore              | ouvert     | 2401  | inchangé          |

  @REF-RG-17
  Plan du scénario: Donner un mandat
    Quand <accords> titulaire sur 2 donne un mandat du <debut> au <terme>
    Alors le motif est <motif>

    Exemples:
      | accords | debut      | terme      | motif |
      | 2       | 28/12/2026 | 31/12/2027 | 0000  |
      | 2       | 23/12/2026 | 23/12/2026 | 0000  |
      | 1       | 28/12/2026 | 31/12/2027 | 1701  |
      | 2       | 22/12/2026 | 31/12/2027 | 1702  |

  @REF-RG-17 @REF-RG-18
  Plan du scénario: Pouvoir d'un mandataire
    Étant donné un mandat du <debut> au <terme>
    Quand on demande s'il est actif le <jour>
    Alors la réponse est <reponse>

    Exemples:
      | debut      | terme      | jour       | reponse |
      | 28/12/2026 | 31/12/2027 | 24/12/2026 | non     |
      | 28/12/2026 | 31/12/2027 | 28/12/2026 | oui     |
      | 23/12/2026 | 23/12/2026 | 23/12/2026 | oui     |
      | 23/12/2026 | 23/12/2026 | 24/12/2026 | non     |
      | 23/12/2026 | 24/12/2026 | 24/12/2026 | oui     |
      | 23/12/2026 | 24/12/2026 | 28/12/2026 | non     |

  @REF-RG-18
  Scénario: Révoquer un mandat en cours
    Étant donné un mandat du 21/12/2026 au 31/12/2027
    Quand un titulaire le révoque
    Alors le motif est 0000

  @REF-RG-18
  Scénario: Révoquer un mandat déjà terminé par un décès
    Étant donné un mandat du 21/12/2026 au 31/12/2027
    Et il a pris fin le 22/12/2026
    Quand un titulaire le révoque
    Alors le motif est 1801

  @REF-RG-20 @REF-RG-30
  Plan du scénario: Deux personnes
    Quand <demandeur> dépose la demande <action> et <valideur> la valide
    Alors le motif est <motif>

    Exemples:
      | demandeur | action | valideur | motif |
      | AGT001    | OUV    | AGT002   | 0000  |
      | AGT001    | OUV    | AGT001   | 3001  |
      | AGT001    | LEV    | AGT002   | 0000  |
      | AGT001    | LEV    | AGT001   | 3001  |

  @REF-RG-20 @REF-RG-30
  Plan du scénario: Effet d'une demande
    Quand AGT001 envoie une demande <type>
    Alors elle s'applique <effet>

    Exemples:
      | type | effet            |
      | OUV  | après validation |
      | LEV  | après validation |
      | BLO  | tout de suite    |
      | DCD  | tout de suite    |
      | RMA  | tout de suite    |

  @REF-RG-22
  Scénario: Clôture demandée par tous les titulaires
    Quand 2 titulaires sur 2 demandent la clôture le 23/12/2026
    Alors le motif est 0000
    Et le compte est à clore au plus tard le 22/01/2027

  @REF-RG-22
  Scénario: Clôture demandée par un seul titulaire
    Quand 1 titulaires sur 2 demandent la clôture le 23/12/2026
    Alors le motif est 2201

  @REF-RG-23
  Plan du scénario: Préavis de la banque
    Étant donné une lettre de la banque du <lettre>
    Quand on demande de clore le <jour>
    Alors le motif est <motif>

    Exemples:
      | lettre     | jour       | motif |
      | 23/12/2026 | 01/03/2027 | 0000  |
      | 23/12/2026 | 23/02/2027 | 0000  |
      | 23/12/2026 | 22/02/2027 | 2301  |
      | 31/12/2026 | 28/02/2027 | 2301  |
      | 31/12/2026 | 01/03/2027 | 0000  |

  @REF-RG-24
  Plan du scénario: Conditions pour clore
    Quand on demande de clore un compte <blocage>, <solde> et <attente>
    Alors les motifs sont <motifs>

    Exemples:
      | blocage      | solde                | attente                       | motifs         |
      | sans blocage | à zéro               | sans rien en attente          | aucun          |
      | sans blocage | qui n'est pas à zéro | sans rien en attente          | 2403           |
      | bloqué       | qui n'est pas à zéro | avec une opération en attente | 2402 2403 2404 |

  @REF-RG-25
  Plan du scénario: Un compte clos
    Quand on demande de <action> un compte clos
    Alors le motif est <motif>

    Exemples:
      | action             | motif |
      | clore              | 0000  |
      | modifier           | 2501  |
      | retirer la clôture | 2501  |

  @REF-RG-29
  Scénario: Date limite de déclaration
    Quand un compte est ouvert le 23/12/2026
    Alors il est à déclarer au plus tard le 30/12/2026

  @REF-RG-31
  Plan du scénario: Une clé déjà employée
    Quand la même clé revient avec <contenu>
    Alors le motif est <motif>

    Exemples:
      | contenu          | motif |
      | le même contenu  | 0000  |
      | un autre contenu | 3101  |
