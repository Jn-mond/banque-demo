      *----------------------------------------------------------------*
      * CPREFAGE - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFAGE
      * REFERENTIEL - MAJORITE A UNE DATE (REF-RG-04)
      *----------------------------------------------------------------*
       01  RAGE-PARMS.
      *    DEUX DATES REELLES, AAAAMMJJ
           05 RAGE-NAISSANCE        PIC X(8).
           05 RAGE-DATE             PIC X(8).
           05 RAGE-RC               PIC 9(4).
              88 RAGE-MAJEUR                VALUE 0000.
              88 RAGE-APPEL-KO              VALUE 0021.
              88 RAGE-MINEUR                VALUE 0401.
