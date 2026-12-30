      *----------------------------------------------------------------*
      * CPREFIBA - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFIBA
      * REFERENTIEL - CALCUL D'UN IBAN ET DE SES DEUX CLES
      * (REF-RG-12)
      *----------------------------------------------------------------*
       01  RIBA-PARMS.
      *    LES PARAMETRES CPT-CODE-BANQUE ET CPT-CODE-GUICHET
           05 RIBA-CODE-BANQUE      PIC X(5).
           05 RIBA-CODE-GUICHET     PIC X(5).
      *    LE NUMERO D'ORDRE, A PARTIR DE 1
           05 RIBA-ORDRE            PIC 9(11).
      *    A ESPACES SI L'APPEL EST REFUSE
           05 RIBA-IBAN.
              10 RIBA-PAYS          PIC X(2).
              10 RIBA-CLE-IBAN      PIC 9(2).
              10 RIBA-BANQUE        PIC X(5).
              10 RIBA-GUICHET       PIC X(5).
              10 RIBA-COMPTE        PIC 9(11).
              10 RIBA-CLE-RIB       PIC 9(2).
           05 RIBA-RC               PIC 9(4).
              88 RIBA-OK                   VALUE 0000.
              88 RIBA-APPEL-KO             VALUE 0027.
