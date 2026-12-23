       IDENTIFICATION DIVISION.
       PROGRAM-ID. UTSOCFET.
      *----------------------------------------------------------------*
      * SOCLE - TESTS UNITAIRES DE SPSOCFET
      * FERMETURES DE T2 PUBLIEES PAR LA BCE, 2026 A 2028
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-CAS-VALEURS.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 mercredi ordinaire'.
           05 FILLER PIC X(8) VALUE '20261223'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 samedi'.
           05 FILLER PIC X(8) VALUE '20260117'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 dimanche'.
           05 FILLER PIC X(8) VALUE '20260118'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 lundi'.
           05 FILLER PIC X(8) VALUE '20260119'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 vendredi'.
           05 FILLER PIC X(8) VALUE '20260116'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 1er janvier 2026'.
           05 FILLER PIC X(8) VALUE '20260101'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 2 janvier 2026'.
           05 FILLER PIC X(8) VALUE '20260102'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 veille du Vendredi saint 2026'.
           05 FILLER PIC X(8) VALUE '20260402'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 Vendredi saint 2026'.
           05 FILLER PIC X(8) VALUE '20260403'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 lundi de Paques 2026'.
           05 FILLER PIC X(8) VALUE '20260406'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 mardi de Paques 2026'.
           05 FILLER PIC X(8) VALUE '20260407'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 1er mai 2026'.
           05 FILLER PIC X(8) VALUE '20260501'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 30 avril 2026'.
           05 FILLER PIC X(8) VALUE '20260430'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 Ascension 2026, T2 ouvert'.
           05 FILLER PIC X(8) VALUE '20260514'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 14 juillet 2026, T2 ouvert'.
           05 FILLER PIC X(8) VALUE '20260714'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 24 decembre 2026'.
           05 FILLER PIC X(8) VALUE '20261224'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 25 decembre 2026'.
           05 FILLER PIC X(8) VALUE '20261225'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 28 decembre 2026'.
           05 FILLER PIC X(8) VALUE '20261228'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 26 decembre 2028, mardi'.
           05 FILLER PIC X(8) VALUE '20281226'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 25 decembre 2028, lundi'.
           05 FILLER PIC X(8) VALUE '20281225'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 31 decembre 2026'.
           05 FILLER PIC X(8) VALUE '20261231'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 Vendredi saint 2027'.
           05 FILLER PIC X(8) VALUE '20270326'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 lundi de Paques 2027'.
           05 FILLER PIC X(8) VALUE '20270329'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 Vendredi saint 2028'.
           05 FILLER PIC X(8) VALUE '20280414'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 lundi de Paques 2028'.
           05 FILLER PIC X(8) VALUE '20280417'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 Paques tot, 21 mars 2008'.
           05 FILLER PIC X(8) VALUE '20080321'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 Paques tot, 24 mars 2008'.
           05 FILLER PIC X(8) VALUE '20080324'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 Paques tard, 23 avril 2038'.
           05 FILLER PIC X(8) VALUE '20380423'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 Paques tard, 26 avril 2038'.
           05 FILLER PIC X(8) VALUE '20380426'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'N'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 29 fevrier 2028'.
           05 FILLER PIC X(8) VALUE '20280229'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 30 fevrier refuse'.
           05 FILLER PIC X(8) VALUE '20280230'.
           05 FILLER PIC X(2) VALUE '61'.
           05 FILLER PIC X(1) VALUE ' '.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 espaces refuses'.
           05 FILLER PIC X(8) VALUE '        '.
           05 FILLER PIC X(2) VALUE '61'.
           05 FILLER PIC X(1) VALUE ' '.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 valide apres un refus'.
           05 FILLER PIC X(8) VALUE '20261223'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(1) VALUE 'O'.
       01  W-CAS-TABLE REDEFINES W-CAS-VALEURS.
           05 W-CAS OCCURS 33 TIMES INDEXED BY IX-CAS.
              10 W-NOM              PIC X(40).
              10 W-DATE             PIC X(8).
              10 W-RC               PIC 9(2).
              10 W-REPONSE          PIC X(1).
       01  W-NB-CAS                 PIC 9(4) VALUE 33.
       01  W-COMPTEURS.
           05 W-NB-OK               PIC 9(4) VALUE 0.
           05 W-NB-KO               PIC 9(4) VALUE 0.
       COPY CPSOCFET.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           DISPLAY 'UTSOCFET - TESTS UNITAIRES DE SPSOCFET'
           PERFORM 1000-EXECUTER-CAS
               VARYING IX-CAS FROM 1 BY 1 UNTIL IX-CAS > W-NB-CAS
           DISPLAY 'BILAN : ' W-NB-OK ' REUSSI(S), '
                   W-NB-KO ' ECHEC(S)'
           IF W-NB-KO > 0
              MOVE 8 TO RETURN-CODE
           ELSE
              MOVE 0 TO RETURN-CODE
           END-IF
           GOBACK.
       1000-EXECUTER-CAS.
           MOVE W-DATE (IX-CAS) TO SFET-DATE
           MOVE 99              TO SFET-RC
           MOVE '?'             TO SFET-REPONSE
           CALL 'SPSOCFET' USING SFET-PARMS
           IF SFET-RC = W-RC (IX-CAS)
              AND SFET-REPONSE = W-REPONSE (IX-CAS)
              ADD 1 TO W-NB-OK
              DISPLAY 'REUSSI  ' W-NOM (IX-CAS)
           ELSE
              ADD 1 TO W-NB-KO
              DISPLAY 'ECHEC   ' W-NOM (IX-CAS)
              DISPLAY '        RC=' SFET-RC ' REPONSE=' SFET-REPONSE
           END-IF.
