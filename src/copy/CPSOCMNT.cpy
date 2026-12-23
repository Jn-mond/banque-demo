      *----------------------------------------------------------------*
      * CPSOCMNT - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPSOCMNT
      * SOCLE - SOMME ET ARRONDI D'UN MONTANT (SOC-RG-21, SOC-RG-22)
      *----------------------------------------------------------------*
       01  SMNT-PARMS.
           05 SMNT-FONCTION         PIC X(1).
              88 SMNT-ADDITIONNER           VALUE 'A'.
              88 SMNT-ARRONDIR              VALUE 'R'.
           05 SMNT-DEVISE           PIC X(3).
              88 SMNT-EN-EUROS              VALUE 'EUR'.
      *    ADDITIONNER : LES DEUX MONTANTS
           05 SMNT-MONTANT-1        PIC S9(13)V9(2) COMP-3.
           05 SMNT-MONTANT-2        PIC S9(13)V9(2) COMP-3.
      *    ARRONDIR : LE RESULTAT D'UN CALCUL, TOUTES SES DECIMALES
           05 SMNT-CALCUL           PIC S9(13)V9(10) COMP-3.
      *    REPONSE, A ZERO SI ELLE EST REFUSEE
           05 SMNT-RESULTAT         PIC S9(13)V9(2) COMP-3.
           05 SMNT-RC               PIC 9(2).
              88 SMNT-OK                    VALUE 00.
              88 SMNT-DEPASSEMENT           VALUE 31.
              88 SMNT-NON-NUMERIQUE         VALUE 32.
              88 SMNT-DEVISE-KO             VALUE 33.
              88 SMNT-FONCTION-KO           VALUE 34.
