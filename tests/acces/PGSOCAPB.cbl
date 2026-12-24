       IDENTIFICATION DIVISION.
       PROGRAM-ID. PGSOCAPB.
      *----------------------------------------------------------------*
      * SOCLE - PILOTE DE TEST DES MODULES D'ACCES : UN APPEL PAR LIGNE
      * LIT SUR L'ENTREE STANDARD : MODULE (3), PUIS SES PARAMETRES.
      * AFFICHE LE COMPTE RENDU SQL, PUIS LES PARAMETRES RENDUS.
      * 'PAU' ET UN NOMBRE A 3 CHIFFRES : ATTENDRE, EN DIXIEMES DE
      * SECONDE. S'ARRETE A LA LIGNE 'FIN'.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-LIGNE.
           05 W-MODULE              PIC X(3).
              88 W-FINI                      VALUE 'FIN'.
           05 W-SUITE.
              10 W-DIXIEMES         PIC 9(3).
              10 FILLER             PIC X(294).
       01  W-ATTENTE.
           05 W-HEURE.
              10 FILLER             PIC X(8).
              10 W-HH               PIC 9(2).
              10 W-MN               PIC 9(2).
              10 W-SS               PIC 9(2).
              10 W-CC               PIC 9(2).
              10 FILLER             PIC X(5).
           05 W-DEPART              PIC S9(9) COMP.
           05 W-ECOULE              PIC S9(9) COMP.
           05 W-DUREE               PIC S9(9) COMP.
           05 W-INSTANT             PIC S9(9) COMP.
       COPY CPSOCSQL.
       COPY CPSOCCNX.
       COPY CPSOCPAS.
       COPY CPSOCJOU.
       COPY CPSOCCAL.
       COPY CPSOCPAR.
       COPY CPSOCATT.
       COPY CPSOCACT.
       COPY CPSOCREF.
       COPY CPSOCENV.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           PERFORM 1000-LIRE
           PERFORM 2000-APPELER UNTIL W-FINI
           GOBACK.
       1000-LIRE.
           MOVE SPACES TO W-LIGNE
           ACCEPT W-LIGNE.
       2000-APPELER.
           MOVE ALL '9' TO SSQL-RESULTAT
           EVALUATE W-MODULE
              WHEN 'CNX'
                 MOVE W-SUITE TO SCNX-PARMS
                 CALL 'DASOCCNX' USING SCNX-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SCNX-PARMS
              WHEN 'PAS'
                 MOVE W-SUITE TO SPAS-PARMS
                 CALL 'DASOCPAS' USING SPAS-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SPAS-PARMS
              WHEN 'JOU'
                 MOVE W-SUITE TO SJOU-PARMS
                 CALL 'DASOCJOU' USING SJOU-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SJOU-PARMS
              WHEN 'CAL'
                 MOVE W-SUITE TO SCAL-PARMS
                 CALL 'DASOCCAL' USING SCAL-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SCAL-PARMS
              WHEN 'PAR'
                 MOVE W-SUITE TO SPAR-PARMS
                 CALL 'DASOCPAR' USING SPAR-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SPAR-PARMS
              WHEN 'ATT'
                 MOVE W-SUITE TO SATT-PARMS
                 CALL 'DASOCATT' USING SATT-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SATT-PARMS
              WHEN 'ACT'
                 MOVE W-SUITE TO SACT-PARMS
                 CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SACT-PARMS
              WHEN 'REF'
                 MOVE W-SUITE TO SREF-PARMS
                 CALL 'DASOCREF' USING SREF-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SREF-PARMS
              WHEN 'ENV'
                 MOVE W-SUITE TO SENV-PARMS
                 CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
                 DISPLAY SSQL-RESULTAT SENV-PARMS
              WHEN 'PAU'
                 PERFORM 3000-ATTENDRE
                 DISPLAY 'PAUSE'
              WHEN OTHER
                 DISPLAY 'MODULE INCONNU'
                 SET W-FINI TO TRUE
           END-EVALUATE
           IF NOT W-FINI
              PERFORM 1000-LIRE
           END-IF.
       3000-ATTENDRE.
           PERFORM 3100-DONNER-L-INSTANT
           MOVE W-INSTANT TO W-DEPART
           MULTIPLY W-DIXIEMES BY 10 GIVING W-DUREE
           MOVE 0 TO W-ECOULE
           PERFORM UNTIL W-ECOULE NOT < W-DUREE
              PERFORM 3100-DONNER-L-INSTANT
              SUBTRACT W-DEPART FROM W-INSTANT GIVING W-ECOULE
              IF W-ECOULE < 0
                 ADD 360000 TO W-ECOULE
              END-IF
           END-PERFORM.
      *    CENTIEMES DE SECONDE DEPUIS LE DEBUT DE L'HEURE.
       3100-DONNER-L-INSTANT.
           MOVE FUNCTION CURRENT-DATE TO W-HEURE
           COMPUTE W-INSTANT = (W-MN * 60 + W-SS) * 100 + W-CC.
