      *----------------------------------------------------------------*
      * CPREFDEL - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFDEL
      * REFERENTIEL - DELAIS EN MOIS ET EN JOURS
      * (REF-RG-05, 22, 23 ET 29)
      *----------------------------------------------------------------*
       01  RDEL-PARMS.
           05 RDEL-FONCTION         PIC X(1).
      *       PREMIER JOUR OU UN EXTRAIT DE REGISTRE A TROIS MOIS
              88 RDEL-FIN-EXTRAIT          VALUE 'E'.
              88 RDEL-FIN-PREAVIS          VALUE 'P'.
              88 RDEL-LIMITE-CLOTURE       VALUE 'C'.
              88 RDEL-LIMITE-DECLARATION   VALUE 'D'.
           05 RDEL-DATE             PIC X(8).
      *    FONCTION C : LE PARAMETRE CPT-CLOT-JOURS
           05 RDEL-JOURS            PIC 9(2).
              88 RDEL-JOURS-ADMIS          VALUES 1 THRU 30.
      *    A ESPACES SI L'APPEL EST REFUSE
           05 RDEL-RESULTAT         PIC X(8).
           05 RDEL-RC               PIC 9(4).
              88 RDEL-OK                   VALUE 0000.
              88 RDEL-APPEL-KO             VALUE 0023.
