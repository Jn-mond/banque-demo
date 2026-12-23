       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPSOCMNT.
      *----------------------------------------------------------------*
      * SOCLE - SOMME DE DEUX MONTANTS, ARRONDI D'UN CALCUL
      * REGLES  : SOC-RG-21 MONTANTS EXACTS, JAMAIS TRONQUES
      *           SOC-RG-22 UN SEUL ARRONDI, AU CENTIME LE PLUS PROCHE ;
      *           UN DEMI-CENTIME S'ELOIGNE DE ZERO
      * SOURCES : DECISIONS DU PROJET D-08 ET D-09
      *           ROUNDED : ENTERPRISE COBOL, LANGUAGE REFERENCE
      *
      * SUR Z/OS, SMNT-CALCUL (23 CHIFFRES) DEMANDE ARITH(EXTEND).
      *----------------------------------------------------------------*
       DATA DIVISION.
       LINKAGE SECTION.
       COPY CPSOCMNT.
       PROCEDURE DIVISION USING SMNT-PARMS.
       0000-PRINCIPAL.
           SET SMNT-OK TO TRUE
           MOVE 0 TO SMNT-RESULTAT
           EVALUATE TRUE
              WHEN NOT SMNT-EN-EUROS
                 SET SMNT-DEVISE-KO TO TRUE
              WHEN SMNT-ADDITIONNER
                 PERFORM 1000-ADDITIONNER
              WHEN SMNT-ARRONDIR
                 PERFORM 2000-ARRONDIR
              WHEN OTHER
                 SET SMNT-FONCTION-KO TO TRUE
           END-EVALUATE
           GOBACK.

       1000-ADDITIONNER.
           IF SMNT-MONTANT-1 IS NUMERIC
              AND SMNT-MONTANT-2 IS NUMERIC
              ADD SMNT-MONTANT-1 SMNT-MONTANT-2 GIVING SMNT-RESULTAT
                 ON SIZE ERROR
                    SET SMNT-DEPASSEMENT TO TRUE
                    MOVE 0 TO SMNT-RESULTAT
              END-ADD
           ELSE
              SET SMNT-NON-NUMERIQUE TO TRUE
           END-IF.

       2000-ARRONDIR.
           IF SMNT-CALCUL IS NUMERIC
              COMPUTE SMNT-RESULTAT ROUNDED = SMNT-CALCUL
                 ON SIZE ERROR
                    SET SMNT-DEPASSEMENT TO TRUE
                    MOVE 0 TO SMNT-RESULTAT
              END-COMPUTE
           ELSE
              SET SMNT-NON-NUMERIQUE TO TRUE
           END-IF.
