      *----------------------------------------------------------------*
      * CPSOCETE - EN-TETE COMMUN DES FICHIERS D'ECHANGE (SOC-RG-15)
      * PARTIE FIXE, POSITIONS 1 A 36. LA SUITE EST EN RESERVE.
      *----------------------------------------------------------------*
       01  SETE-EN-TETE.
           05 SETE-TYPE             PIC X(1).
           05 SETE-CONTRAT          PIC X(10).
           05 SETE-VERSION.
              10 SETE-MAJEURE       PIC 9(2).
              10 SETE-POINT         PIC X(1).
              10 SETE-MINEURE       PIC 9(2).
           05 SETE-EMETTEUR         PIC X(3).
      *    AAAAMMJJ, OU 00010101 AVANT LA PREMIERE OUVERTURE
           05 SETE-DATE             PIC X(8).
              88 SETE-AVANT-OUVERTURE       VALUE '00010101'.
           05 SETE-NUMERO           PIC 9(9).
