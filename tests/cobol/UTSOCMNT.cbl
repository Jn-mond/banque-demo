       IDENTIFICATION DIVISION.
       PROGRAM-ID. UTSOCMNT.
      *----------------------------------------------------------------*
      * SOCLE - TESTS UNITAIRES DE SPSOCMNT
      * W-ALTERE : ZONE REMPLIE D'ESPACES AVANT L'APPEL (1, 2 OU
      * 3 = CALCUL), COMME UN ENREGISTREMENT ABIME.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-CAS-VALEURS.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 0,10 + 0,20'.
           05 FILLER PIC X(1) VALUE 'A'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +0.10
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0.20
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC S9(13)V9(2) VALUE +0.30
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 somme au maximum'.
           05 FILLER PIC X(1) VALUE 'A'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +9999999999999.98
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0.01
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC S9(13)V9(2) VALUE +9999999999999.99
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 maximum depasse'.
           05 FILLER PIC X(1) VALUE 'A'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +9999999999999.99
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0.01
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '31'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 minimum depasse'.
           05 FILLER PIC X(1) VALUE 'A'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE -9999999999999.99
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE -0.01
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '31'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 somme nulle'.
           05 FILLER PIC X(1) VALUE 'A'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +12.34
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE -12.34
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 devise inconnue'.
           05 FILLER PIC X(1) VALUE 'A'.
           05 FILLER PIC X(3) VALUE 'USD'.
           05 FILLER PIC S9(13)V9(2) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '33'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 fonction inconnue'.
           05 FILLER PIC X(1) VALUE '?'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '34'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 premier montant illisible'.
           05 FILLER PIC X(1) VALUE 'A'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '1'.
           05 FILLER PIC X(2) VALUE '32'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-21 second montant illisible'.
           05 FILLER PIC X(1) VALUE 'A'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '2'.
           05 FILLER PIC X(2) VALUE '32'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-22 10,004'.
           05 FILLER PIC X(1) VALUE 'R'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +10.004
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC S9(13)V9(2) VALUE +10.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-22 10,005 s eloigne de zero'.
           05 FILLER PIC X(1) VALUE 'R'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +10.005
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC S9(13)V9(2) VALUE +10.01
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-22 -10,005 s eloigne de zero'.
           05 FILLER PIC X(1) VALUE 'R'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE -10.005
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC S9(13)V9(2) VALUE -10.01
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-22 juste sous le demi-centime'.
           05 FILLER PIC X(1) VALUE 'R'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +10.0049999999
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '00'.
           05 FILLER PIC S9(13)V9(2) VALUE +10.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-22 maximum depasse en arrondi'.
           05 FILLER PIC X(1) VALUE 'R'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +9999999999999.995
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '0'.
           05 FILLER PIC X(2) VALUE '31'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(40) VALUE
              'SOC-RG-22 calcul illisible'.
           05 FILLER PIC X(1) VALUE 'R'.
           05 FILLER PIC X(3) VALUE 'EUR'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC S9(13)V9(10) VALUE +1.00
                              SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER PIC X(1) VALUE '3'.
           05 FILLER PIC X(2) VALUE '32'.
           05 FILLER PIC S9(13)V9(2) VALUE +0
                              SIGN IS LEADING SEPARATE CHARACTER.
       01  W-CAS-TABLE REDEFINES W-CAS-VALEURS.
           05 W-CAS OCCURS 15 TIMES INDEXED BY IX-CAS.
              10 W-NOM              PIC X(40).
              10 W-FONCTION         PIC X(1).
              10 W-DEVISE           PIC X(3).
              10 W-MONTANT-1        PIC S9(13)V9(2)
                                    SIGN IS LEADING SEPARATE CHARACTER.
              10 W-MONTANT-2        PIC S9(13)V9(2)
                                    SIGN IS LEADING SEPARATE CHARACTER.
              10 W-CALCUL           PIC S9(13)V9(10)
                                    SIGN IS LEADING SEPARATE CHARACTER.
              10 W-ALTERE           PIC X(1).
              10 W-RC               PIC 9(2).
              10 W-RESULTAT         PIC S9(13)V9(2)
                                    SIGN IS LEADING SEPARATE CHARACTER.
       01  W-NB-CAS                 PIC 9(4) VALUE 15.
       01  W-COMPTEURS.
           05 W-NB-OK               PIC 9(4) VALUE 0.
           05 W-NB-KO               PIC 9(4) VALUE 0.
       COPY CPSOCMNT.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           DISPLAY 'UTSOCMNT - TESTS UNITAIRES DE SPSOCMNT'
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
           MOVE W-FONCTION (IX-CAS)  TO SMNT-FONCTION
           MOVE W-DEVISE (IX-CAS)    TO SMNT-DEVISE
           MOVE W-MONTANT-1 (IX-CAS) TO SMNT-MONTANT-1
           MOVE W-MONTANT-2 (IX-CAS) TO SMNT-MONTANT-2
           MOVE W-CALCUL (IX-CAS)    TO SMNT-CALCUL
           MOVE 77                   TO SMNT-RESULTAT
           MOVE 99                   TO SMNT-RC
      *    MONTANT-1 : OCTETS 5 A 12 ; MONTANT-2 : 13 A 20 ;
      *    CALCUL : 21 A 32.
           EVALUATE W-ALTERE (IX-CAS)
              WHEN '1'
                 MOVE SPACES TO SMNT-PARMS (5:8)
              WHEN '2'
                 MOVE SPACES TO SMNT-PARMS (13:8)
              WHEN '3'
                 MOVE SPACES TO SMNT-PARMS (21:12)
              WHEN OTHER
                 CONTINUE
           END-EVALUATE
           CALL 'SPSOCMNT' USING SMNT-PARMS
           IF SMNT-RC = W-RC (IX-CAS)
              AND SMNT-RESULTAT = W-RESULTAT (IX-CAS)
              ADD 1 TO W-NB-OK
              DISPLAY 'REUSSI  ' W-NOM (IX-CAS)
           ELSE
              ADD 1 TO W-NB-KO
              DISPLAY 'ECHEC   ' W-NOM (IX-CAS)
              DISPLAY '        RC=' SMNT-RC
                      ' RESULTAT=' SMNT-RESULTAT
           END-IF.
