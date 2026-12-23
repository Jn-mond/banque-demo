       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPSOCCTR.
      *----------------------------------------------------------------*
      * SOCLE - UN FICHIER D'ECHANGE EST COMPLET, ET SA VERSION CONNUE
      * REGLES  : SOC-RG-15, SOC-RG-16
      * SOURCES : DECISIONS DU PROJET D-10 ET D-16
      *
      * LE SUIVI (ETAT, NOMBRE, TOTAL) EST DANS LA ZONE DE L'APPELANT.
      * LA RESERVE N'EST JAMAIS CONTROLEE : UNE VERSION MINEURE PEUT
      * LUI DONNER UN SENS.
      *----------------------------------------------------------------*
       DATA DIVISION.
       LOCAL-STORAGE SECTION.
       01  L-TYPE                   PIC X(1).
           88 L-CORPS                        VALUES '1' THRU '8'.
           88 L-FIN                          VALUE '9'.
       COPY CPSOCETE.
       COPY CPSOCEFI.
       COPY CPSOCDAT.
       LINKAGE SECTION.
       COPY CPSOCCTR.
       PROCEDURE DIVISION USING SCTR-PARMS.
       0000-PRINCIPAL.
           EVALUATE TRUE
              WHEN SCTR-COMMENCER
                 PERFORM 1000-COMMENCER
              WHEN SCTR-REFUSE
                 CONTINUE
              WHEN SCTR-LIRE
                 PERFORM 2000-LIRE
              WHEN SCTR-TERMINER
                 PERFORM 3000-TERMINER
              WHEN OTHER
                 SET SCTR-APPEL-KO TO TRUE
           END-EVALUATE
           PERFORM 9000-CONCLURE
           GOBACK.

       1000-COMMENCER.
           SET SCTR-OK TO TRUE
           SET SCTR-ATTEND-EN-TETE TO TRUE
           MOVE 0      TO SCTR-NOMBRE
           MOVE 0      TO SCTR-TOTAL
           MOVE SPACES TO SCTR-EMETTEUR
           MOVE SPACES TO SCTR-DATE
           MOVE 0      TO SCTR-NUMERO
           IF SCTR-CONTRAT = SPACES OR SCTR-MAJEURE IS NOT NUMERIC
              SET SCTR-APPEL-KO TO TRUE
           END-IF.

       2000-LIRE.
           MOVE SCTR-LIGNE (1:1) TO L-TYPE
           EVALUATE TRUE
              WHEN SCTR-ATTEND-EN-TETE
                 PERFORM 2100-LIRE-EN-TETE
              WHEN SCTR-FIN-LUE
                 SET SCTR-APRES-LA-FIN TO TRUE
              WHEN NOT SCTR-DANS-LE-CORPS
                 SET SCTR-APPEL-KO TO TRUE
              WHEN L-CORPS
                 PERFORM 2200-COMPTER
              WHEN L-FIN
                 PERFORM 2300-LIRE-FIN
              WHEN OTHER
                 SET SCTR-TYPE-KO TO TRUE
           END-EVALUATE.

       2100-LIRE-EN-TETE.
           MOVE SCTR-LIGNE TO SETE-EN-TETE
           EVALUATE TRUE
              WHEN SETE-TYPE NOT = '0'
                 SET SCTR-EN-TETE-ABSENT TO TRUE
              WHEN SETE-CONTRAT NOT = SCTR-CONTRAT
                 SET SCTR-CONTRAT-KO TO TRUE
              WHEN SETE-MAJEURE IS NOT NUMERIC
              WHEN SETE-POINT NOT = '.'
              WHEN SETE-MINEURE IS NOT NUMERIC
                 SET SCTR-VERSION-KO TO TRUE
              WHEN SETE-MAJEURE NOT = SCTR-MAJEURE
                 SET SCTR-VERSION-KO TO TRUE
              WHEN OTHER
                 PERFORM 2110-LIRE-IDENTITE
           END-EVALUATE.

       2110-LIRE-IDENTITE.
           IF NOT SETE-AVANT-OUVERTURE
              MOVE SETE-DATE TO SDAT-DATE
              CALL 'SPSOCDAT' USING SDAT-PARMS
              IF NOT SDAT-OK
                 SET SCTR-EN-TETE-KO TO TRUE
              END-IF
           END-IF
           IF SETE-NUMERO IS NOT NUMERIC
              SET SCTR-EN-TETE-KO TO TRUE
           ELSE
              IF SETE-NUMERO = 0
                 SET SCTR-EN-TETE-KO TO TRUE
              END-IF
           END-IF
           IF SETE-EMETTEUR IS NOT ALPHABETIC-UPPER
              OR SETE-EMETTEUR (1:1) = SPACE
              OR SETE-EMETTEUR (2:1) = SPACE
              OR SETE-EMETTEUR (3:1) = SPACE
              SET SCTR-EN-TETE-KO TO TRUE
           END-IF
           IF SCTR-OK
              MOVE SETE-EMETTEUR TO SCTR-EMETTEUR
              MOVE SETE-DATE     TO SCTR-DATE
              MOVE SETE-NUMERO   TO SCTR-NUMERO
              SET SCTR-DANS-LE-CORPS TO TRUE
           END-IF.

       2200-COMPTER.
           IF SCTR-MONTANT IS NUMERIC
              ADD 1 TO SCTR-NOMBRE
                 ON SIZE ERROR SET SCTR-NOMBRE-KO TO TRUE
              END-ADD
              ADD SCTR-MONTANT TO SCTR-TOTAL
                 ON SIZE ERROR SET SCTR-TOTAL-KO TO TRUE
              END-ADD
           ELSE
              SET SCTR-MONTANT-KO TO TRUE
           END-IF.

       2300-LIRE-FIN.
           MOVE SCTR-LIGNE TO SEFI-FIN
           EVALUATE TRUE
              WHEN SEFI-NOMBRE IS NOT NUMERIC
              WHEN SEFI-TOTAL IS NOT NUMERIC
                 SET SCTR-FIN-KO TO TRUE
              WHEN SEFI-NOMBRE NOT = SCTR-NOMBRE
                 SET SCTR-NOMBRE-KO TO TRUE
              WHEN SEFI-TOTAL NOT = SCTR-TOTAL
                 SET SCTR-TOTAL-KO TO TRUE
              WHEN OTHER
                 SET SCTR-FIN-LUE TO TRUE
           END-EVALUATE.

       3000-TERMINER.
           EVALUATE TRUE
              WHEN SCTR-FIN-LUE
                 SET SCTR-ACCEPTE TO TRUE
              WHEN SCTR-ATTEND-EN-TETE
                 SET SCTR-EN-TETE-ABSENT TO TRUE
              WHEN SCTR-DANS-LE-CORPS
                 SET SCTR-FIN-ABSENTE TO TRUE
              WHEN OTHER
                 SET SCTR-APPEL-KO TO TRUE
           END-EVALUATE.

       9000-CONCLURE.
           EVALUATE TRUE
              WHEN SCTR-OK
                 SET SCTR-CODE-NORMAL TO TRUE
              WHEN SCTR-NOMBRE-KO
              WHEN SCTR-TOTAL-KO
                 SET SCTR-CODE-FAUX TO TRUE
                 SET SCTR-REFUSE TO TRUE
              WHEN OTHER
                 SET SCTR-CODE-ABIME TO TRUE
                 SET SCTR-REFUSE TO TRUE
           END-EVALUATE.
