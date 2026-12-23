      *----------------------------------------------------------------*
      * CPSOCTYP - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPSOCTYP
      * SOCLE - TYPE ET BORNES D'UN PARAMETRE (SOC-RG-12)
      *
      * ECRITURE D'UNE VALEUR, CADREE A GAUCHE, UNE SEULE FORME :
      *   N : 30       -5        13 CHIFFRES AU PLUS, SANS ZERO INUTILE
      *   M : 12.50    -0.05     DE MEME, PUIS POINT ET 2 DECIMALES
      *   D : 20261224           AAAAMMJJ
      *   T : TEXTE PRESENT DANS LA LISTE DU PARAMETRE
      *----------------------------------------------------------------*
       01  STYP-PARMS.
           05 STYP-ENTREE.
              10 STYP-TYPE          PIC X(1).
                 88 STYP-NOMBRE             VALUE 'N'.
                 88 STYP-MONTANT            VALUE 'M'.
                 88 STYP-DATE               VALUE 'D'.
                 88 STYP-TEXTE              VALUE 'T'.
      *       TYPE T : LA VALEUR A-T-ELLE ETE TROUVEE DANS LA LISTE ?
              10 STYP-PRESENCE      PIC X(1).
                 88 STYP-DANS-LA-LISTE      VALUE 'O'.
              10 STYP-MINI          PIC X(50).
              10 STYP-MAXI          PIC X(50).
              10 STYP-VALEUR        PIC X(50).
           05 STYP-RC               PIC 9(2).
              88 STYP-OK                    VALUE 00.
              88 STYP-TYPE-KO               VALUE 71.
              88 STYP-DEFINITION-KO         VALUE 72.
              88 STYP-FORMAT-KO             VALUE 73.
              88 STYP-TROP-PETIT            VALUE 74.
              88 STYP-TROP-GRAND            VALUE 75.
              88 STYP-HORS-LISTE            VALUE 76.
