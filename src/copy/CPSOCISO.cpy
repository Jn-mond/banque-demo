      *----------------------------------------------------------------*
      * CPSOCISO - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPSOCISO
      * SOCLE - DATE DU COBOL (AAAAMMJJ) ET DATE DE DB2 (AAAA-MM-JJ)
      *----------------------------------------------------------------*
       01  SISO-PARMS.
           05 SISO-FONCTION         PIC X(1).
              88 SISO-ALLONGER              VALUE 'A'.
              88 SISO-RACCOURCIR            VALUE 'R'.
           05 SISO-COURTE.
              10 SISO-ANNEE         PIC X(4).
              10 SISO-MOIS          PIC X(2).
              10 SISO-JOUR          PIC X(2).
           05 SISO-LONGUE.
              10 SISO-L-ANNEE       PIC X(4).
              10 SISO-L-TIRET-1     PIC X(1).
              10 SISO-L-MOIS        PIC X(2).
              10 SISO-L-TIRET-2     PIC X(1).
              10 SISO-L-JOUR        PIC X(2).
