       IDENTIFICATION DIVISION.
       PROGRAM-ID. UTSOCDAT.
      *----------------------------------------------------------------*
      * SOCLE - TESTS UNITAIRES DE SPSOCDAT
      * DATE REELLE, NUMERO DE JOUR (CALCULE PAR AILLEURS EN .NET)
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-CAS-VALEURS.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 date courante'.
           05 FILLER PIC X(8) VALUE '20261223'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(9) VALUE '000155585'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 premier jour admis'.
           05 FILLER PIC X(8) VALUE '16010101'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(9) VALUE '000000001'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 dernier jour admis'.
           05 FILLER PIC X(8) VALUE '99991231'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(9) VALUE '003067671'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 29 fevrier bissextile'.
           05 FILLER PIC X(8) VALUE '20280229'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(9) VALUE '000156018'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 29 fevrier 2000'.
           05 FILLER PIC X(8) VALUE '20000229'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(9) VALUE '000145791'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 29 fevrier 2100'.
           05 FILLER PIC X(8) VALUE '21000229'.
           05 FILLER PIC X(2) VALUE '54'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 29 fevrier 2027'.
           05 FILLER PIC X(8) VALUE '20270229'.
           05 FILLER PIC X(2) VALUE '54'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 30 fevrier 2028'.
           05 FILLER PIC X(8) VALUE '20280230'.
           05 FILLER PIC X(2) VALUE '54'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 30 avril'.
           05 FILLER PIC X(8) VALUE '20260430'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(9) VALUE '000155348'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 31 avril'.
           05 FILLER PIC X(8) VALUE '20260431'.
           05 FILLER PIC X(2) VALUE '54'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 31 decembre'.
           05 FILLER PIC X(8) VALUE '20261231'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(9) VALUE '000155593'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 32 janvier'.
           05 FILLER PIC X(8) VALUE '20260132'.
           05 FILLER PIC X(2) VALUE '54'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 jour zero'.
           05 FILLER PIC X(8) VALUE '20260100'.
           05 FILLER PIC X(2) VALUE '54'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 mois zero'.
           05 FILLER PIC X(8) VALUE '20260015'.
           05 FILLER PIC X(2) VALUE '53'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 mois 13'.
           05 FILLER PIC X(8) VALUE '20261315'.
           05 FILLER PIC X(2) VALUE '53'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 annee 1600'.
           05 FILLER PIC X(8) VALUE '16001231'.
           05 FILLER PIC X(2) VALUE '52'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 avant la premiere ouverture'.
           05 FILLER PIC X(8) VALUE '00010101'.
           05 FILLER PIC X(2) VALUE '52'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 zeros'.
           05 FILLER PIC X(8) VALUE '00000000'.
           05 FILLER PIC X(2) VALUE '52'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 espaces'.
           05 FILLER PIC X(8) VALUE '        '.
           05 FILLER PIC X(2) VALUE '51'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 lettres'.
           05 FILLER PIC X(8) VALUE '2026AB01'.
           05 FILLER PIC X(2) VALUE '51'.
           05 FILLER PIC X(9) VALUE '000000000'.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-07 valide apres un refus'.
           05 FILLER PIC X(8) VALUE '20261224'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC X(9) VALUE '000155586'.
       01  W-CAS-TABLE REDEFINES W-CAS-VALEURS.
           05 W-CAS OCCURS 21 TIMES INDEXED BY IX-CAS.
              10 W-NOM              PIC X(40).
              10 W-DATE             PIC X(8).
              10 W-RC               PIC 9(2).
              10 W-JOUR             PIC 9(9).
       01  W-NB-CAS                 PIC 9(4) VALUE 21.
       01  W-COMPTEURS.
           05 W-NB-OK               PIC 9(4) VALUE 0.
           05 W-NB-KO               PIC 9(4) VALUE 0.
       COPY CPSOCDAT.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           DISPLAY 'UTSOCDAT - TESTS UNITAIRES DE SPSOCDAT'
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
           MOVE W-DATE (IX-CAS) TO SDAT-DATE
           MOVE 99              TO SDAT-RC
           MOVE 999             TO SDAT-JOUR
           CALL 'SPSOCDAT' USING SDAT-PARMS
           IF SDAT-RC = W-RC (IX-CAS)
              AND SDAT-JOUR = W-JOUR (IX-CAS)
              ADD 1 TO W-NB-OK
              DISPLAY 'REUSSI  ' W-NOM (IX-CAS)
           ELSE
              ADD 1 TO W-NB-KO
              DISPLAY 'ECHEC   ' W-NOM (IX-CAS)
              DISPLAY '        RC=' SDAT-RC ' JOUR=' SDAT-JOUR
           END-IF.
