       IDENTIFICATION DIVISION.
       PROGRAM-ID. UTSOCCTR.
      *----------------------------------------------------------------*
      * SOCLE - TESTS UNITAIRES DE SPSOCCTR
      * CE QUE LES TESTS PYTHON NE PEUVENT PAS PROVOQUER : MONTANT
      * ILLISIBLE, COMPTEUR OU TOTAL AU MAXIMUM. PUIS LE CAS NORMAL.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-CAS-VALEURS.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-15 montant illisible'.
           05 FILLER PIC X(5) VALUE '7912R'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-15 compteur au maximum'.
           05 FILLER PIC X(5) VALUE '8816R'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-15 total au maximum'.
           05 FILLER PIC X(5) VALUE '8916R'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-15 enregistrement normal'.
           05 FILLER PIC X(5) VALUE '0000D'.
       01  W-CAS-TABLE REDEFINES W-CAS-VALEURS.
           05 W-CAS OCCURS 4 TIMES INDEXED BY IX-CAS.
              10 W-NOM              PIC X(40).
              10 W-ATTENDU          PIC X(5).
       01  W-RANG                   PIC 9(4).
       01  W-OBTENU.
           05 W-RC                  PIC 9(2).
           05 W-CODE                PIC 9(2).
           05 W-ETAT                PIC X(1).
       01  W-COMPTEURS.
           05 W-NB-OK               PIC 9(4) VALUE 0.
           05 W-NB-KO               PIC 9(4) VALUE 0.
       COPY CPSOCCTR.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           DISPLAY 'UTSOCCTR - TESTS UNITAIRES DE SPSOCCTR'
           PERFORM 1000-EXECUTER-CAS
               VARYING W-RANG FROM 1 BY 1 UNTIL W-RANG > 4
           DISPLAY 'BILAN : ' W-NB-OK ' REUSSI(S), '
                   W-NB-KO ' ECHEC(S)'
           IF W-NB-KO > 0
              MOVE 8 TO RETURN-CODE
           ELSE
              MOVE 0 TO RETURN-CODE
           END-IF
           GOBACK.
       1000-EXECUTER-CAS.
           SET IX-CAS TO W-RANG
           MOVE SPACES TO SCTR-LIGNE
           MOVE 0 TO SCTR-MONTANT
           MOVE 'JOURNEE' TO SCTR-CONTRAT
           MOVE 1 TO SCTR-MAJEURE
           SET SCTR-COMMENCER TO TRUE
           CALL 'SPSOCCTR' USING SCTR-PARMS
           SET SCTR-LIRE TO TRUE
           MOVE '0JOURNEE   01.00SOC20261223000000001' TO SCTR-LIGNE
           CALL 'SPSOCCTR' USING SCTR-PARMS
           MOVE '1' TO SCTR-LIGNE
           MOVE 0.01 TO SCTR-MONTANT
           EVALUATE W-RANG
      *       SCTR-MONTANT : OCTETS 134 A 141
              WHEN 1
                 MOVE SPACES TO SCTR-PARMS (134:8)
              WHEN 2
                 MOVE 999999999 TO SCTR-NOMBRE
              WHEN 3
                 MOVE 999999999999999.99 TO SCTR-TOTAL
              WHEN OTHER
                 CONTINUE
           END-EVALUATE
           CALL 'SPSOCCTR' USING SCTR-PARMS
           MOVE SCTR-RC   TO W-RC
           MOVE SCTR-CODE TO W-CODE
           MOVE SCTR-ETAT TO W-ETAT
           IF W-OBTENU = W-ATTENDU (IX-CAS)
              ADD 1 TO W-NB-OK
              DISPLAY 'REUSSI  ' W-NOM (IX-CAS)
           ELSE
              ADD 1 TO W-NB-KO
              DISPLAY 'ECHEC   ' W-NOM (IX-CAS)
              DISPLAY '        OBTENU=' W-OBTENU
           END-IF.
