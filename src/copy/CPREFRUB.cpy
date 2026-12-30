      *----------------------------------------------------------------*
      * CPREFRUB - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFRUB
      * REFERENTIEL - RUBRIQUES D'UNE DEMANDE
      * (REF-RG-30)
      *----------------------------------------------------------------*
       01  RRUB-PARMS.
           05 RRUB-ENTREE.
              10 RRUB-SENS          PIC X(1).
                 88 RRUB-DEMANDE           VALUE 'D'.
                 88 RRUB-VALIDATION        VALUE 'V'.
              10 RRUB-TYPE          PIC X(3).
      *       LE NOMBRE RECU, MEME AU-DELA DE LA TABLE
              10 RRUB-NOMBRE        PIC 9(5).
                 88 RRUB-NOMBRE-ADMIS      VALUES 0 THRU 300.
              10 RRUB-RUBRIQUE      OCCURS 300 TIMES.
                 15 RRUB-NOM        PIC X(8).
                 15 RRUB-RANG       PIC X(3).
                 15 RRUB-VALEUR     PIC X(100).
           05 RRUB-RC               PIC 9(4).
              88 RRUB-OK                   VALUE 0000.
              88 RRUB-APPEL-KO             VALUE 0033.
              88 RRUB-ABSENTE              VALUE 3004.
              88 RRUB-INCONNUE-OU-DOUBLE   VALUE 3005.
              88 RRUB-TYPE-KO              VALUE 3007.
              88 RRUB-RANG-KO              VALUE 3008.
              88 RRUB-TROP-DE-RUBRIQUES    VALUE 3009.
