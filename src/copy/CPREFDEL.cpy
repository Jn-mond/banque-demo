      *----------------------------------------------------------------*
      * CPREFDEL - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFDEL
      * REFERENTIEL - DELAIS COMPTES EN MOIS (REF-RG-05)
      *----------------------------------------------------------------*
       01  RDEL-PARMS.
           05 RDEL-FONCTION         PIC X(1).
      *       PREMIER JOUR OU UN EXTRAIT DE REGISTRE A TROIS MOIS
              88 RDEL-FIN-EXTRAIT           VALUE 'E'.
           05 RDEL-DATE             PIC X(8).
      *    A ESPACES SI L'APPEL EST REFUSE
           05 RDEL-RESULTAT         PIC X(8).
           05 RDEL-RC               PIC 9(4).
              88 RDEL-OK                    VALUE 0000.
              88 RDEL-APPEL-KO              VALUE 0023.
