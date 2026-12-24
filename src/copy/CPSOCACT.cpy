      *----------------------------------------------------------------*
      * CPSOCACT - PARAMETRES D'APPEL DU SOUS-PROGRAMME DASOCACT
      * SOCLE - ACTIONS SENSIBLES (SOC-RG-14 ET SOC-RG-18)
      *----------------------------------------------------------------*
       01  SACT-PARMS.
           05 SACT-FONCTION         PIC X(1).
              88 SACT-DEMANDER              VALUE 'D'.
              88 SACT-AJOUTER-DETAIL        VALUE 'T'.
              88 SACT-RELIRE                VALUE 'L'.
      *       PAR AGENT ET CLE
              88 SACT-CHERCHER-DEMANDE      VALUE 'C'.
      *       PREMIER DETAIL APRES SACT-LIGNE
              88 SACT-DETAIL-SUIVANT        VALUE 'S'.
              88 SACT-VALIDER               VALUE 'V'.
      *       PAR VALIDEUR ET CLE
              88 SACT-CHERCHER-VALIDATION   VALUE 'K'.
              88 SACT-REFUSER               VALUE 'X'.
           05 SACT-REF              PIC X(21).
           05 SACT-TYPE             PIC X(3).
           05 SACT-AGENT            PIC X(6).
           05 SACT-CLE              PIC X(35).
      *    A ESPACES TANT QUE LA DEMANDE N'EST PAS VALIDEE
           05 SACT-VALIDEUR         PIC X(6).
           05 SACT-PASSAGE          PIC 9(18).
           05 SACT-MOTIF            PIC X(2).
           05 SACT-LIGNE            PIC 9(9).
           05 SACT-SENS             PIC X(1).
           05 SACT-OBJET            PIC X(16).
           05 SACT-DATE             PIC X(8).
           05 SACT-VALEUR           PIC X(50).
