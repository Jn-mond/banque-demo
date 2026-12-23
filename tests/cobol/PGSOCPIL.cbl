       IDENTIFICATION DIVISION.
       PROGRAM-ID. PGSOCPIL.
      *----------------------------------------------------------------*
      * SOCLE - PILOTE DE TEST : AFFICHE LES REPONSES DES MODULES
      * LIGNE D : DATE, COMPTE RENDU ET NUMERO DE JOUR (SPSOCDAT), POUR
      *           LES 10 000 VALEURS DE MMJJ DE HUIT ANNEES
      * LIGNE F : DATE, COMPTE RENDU ET REPONSE (SPSOCFET), POUR CHAQUE
      *           JOUR DU 01/01/2001 AU 31/12/2100
      * TESTS/PYTHON COMPARE CES LIGNES A UN CALCUL INDEPENDANT.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-ANNEES-VALEURS         PIC X(32)
                         VALUE '16001601190020002027202821009999'.
       01  W-ANNEES REDEFINES W-ANNEES-VALEURS.
           05 W-ANNEE               PIC X(4) OCCURS 8 TIMES
                                    INDEXED BY IX-ANNEE.
       01  W-MMJJ                   PIC 9(4) VALUE 0.
       01  W-MMJJ-FIN               PIC 9(1) VALUE 0.
           88 W-MMJJ-FINI                    VALUE 1.
       01  W-DATE-COURANTE          PIC 9(8) VALUE 0.
       01  W-JOUR                   PIC 9(9) VALUE 0.
       01  W-PREMIER                PIC 9(9) VALUE 0.
       01  W-DERNIER                PIC 9(9) VALUE 0.
       COPY CPSOCDAT.
       COPY CPSOCFET.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           PERFORM 1000-PARCOURIR-UNE-ANNEE
               VARYING IX-ANNEE FROM 1 BY 1 UNTIL IX-ANNEE > 8
           COMPUTE W-PREMIER = FUNCTION INTEGER-OF-DATE (20010101)
           COMPUTE W-DERNIER = FUNCTION INTEGER-OF-DATE (21001231)
           PERFORM 2000-AFFICHER-FERMETURE
               VARYING W-JOUR FROM W-PREMIER BY 1
               UNTIL W-JOUR > W-DERNIER
           GOBACK.
       1000-PARCOURIR-UNE-ANNEE.
           MOVE 0 TO W-MMJJ-FIN
           MOVE 0 TO W-MMJJ
           PERFORM 1100-AFFICHER-DATE UNTIL W-MMJJ-FINI.
       1100-AFFICHER-DATE.
           MOVE W-ANNEE (IX-ANNEE) TO SDAT-DATE (1:4)
           MOVE W-MMJJ             TO SDAT-DATE (5:4)
           CALL 'SPSOCDAT' USING SDAT-PARMS
           MOVE SDAT-JOUR TO W-JOUR
           DISPLAY 'D ' SDAT-DATE ' ' SDAT-RC ' ' W-JOUR
           IF W-MMJJ = 9999
              SET W-MMJJ-FINI TO TRUE
           ELSE
              ADD 1 TO W-MMJJ
           END-IF.
       2000-AFFICHER-FERMETURE.
           COMPUTE W-DATE-COURANTE = FUNCTION DATE-OF-INTEGER (W-JOUR)
           MOVE W-DATE-COURANTE TO SFET-DATE
           CALL 'SPSOCFET' USING SFET-PARMS
           DISPLAY 'F ' SFET-DATE ' ' SFET-RC ' ' SFET-REPONSE.
