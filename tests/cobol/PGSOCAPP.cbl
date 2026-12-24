       IDENTIFICATION DIVISION.
       PROGRAM-ID. PGSOCAPP.
      *----------------------------------------------------------------*
      * SOCLE - PILOTE DE TEST : UN APPEL PAR LIGNE RECUE
      * LIT SUR L'ENTREE STANDARD : MODULE (3), PUIS SES PARAMETRES EN
      * CLAIR. AFFICHE LE COMPTE RENDU. S'ARRETE A LA LIGNE 'FIN'.
      * LES LIGNES SONT ECRITES PAR TESTS/PYTHON/PILOTE.PY.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-LIGNE.
           05 W-MODULE              PIC X(3).
              88 W-FINI                      VALUE 'FIN'.
           05 W-SUITE               PIC X(197).
       01  W-MNT REDEFINES W-LIGNE.
           05 FILLER                PIC X(3).
           05 W-MNT-FONCTION        PIC X(1).
           05 W-MNT-DEVISE          PIC X(3).
           05 W-MNT-1               PIC S9(13)V9(2)
                                    SIGN IS LEADING SEPARATE CHARACTER.
           05 W-MNT-2               PIC S9(13)V9(2)
                                    SIGN IS LEADING SEPARATE CHARACTER.
           05 W-MNT-CALCUL          PIC S9(13)V9(10)
                                    SIGN IS LEADING SEPARATE CHARACTER.
           05 FILLER                PIC X(137).
       01  W-CTR REDEFINES W-LIGNE.
           05 FILLER                PIC X(3).
           05 W-CTR-FONCTION        PIC X(1).
           05 W-CTR-CONTRAT         PIC X(10).
           05 W-CTR-MAJEURE         PIC 9(2).
           05 W-CTR-MONTANT         PIC S9(13)V9(2)
                                    SIGN IS LEADING SEPARATE CHARACTER.
           05 W-CTR-LIGNE           PIC X(120).
           05 FILLER                PIC X(48).
       01  W-CLO REDEFINES W-LIGNE.
           05 FILLER                PIC X(3).
           05 W-CLO-FONCTION        PIC X(1).
           05 W-CLO-DEMANDEE        PIC X(8).
           05 W-CLO-BANQUE          PIC X(1).
           05 W-CLO-OUVERTE         PIC X(8).
           05 W-CLO-PASSE           PIC X(1).
           05 W-CLO-MANQUANTS       PIC 9(9).
           05 W-CLO-ENVOI           PIC X(1).
           05 W-CLO-SUIVANTE        PIC X(8).
           05 W-CLO-FIN             PIC X(8).
           05 W-CLO-MINI            PIC 9(9).
           05 FILLER                PIC X(143).
       01  W-RESULTAT               PIC S9(13)V9(2)
                                    SIGN IS LEADING SEPARATE CHARACTER.
       COPY CPSOCMNT.
       COPY CPSOCTYP.
       COPY CPSOCCTR.
       COPY CPSOCSEN.
       COPY CPSOCCLO.
       COPY CPSOCSQL.
       COPY CPSOCISO.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           PERFORM 1000-LIRE
           PERFORM 2000-APPELER UNTIL W-FINI
           GOBACK.
       1000-LIRE.
           MOVE SPACES TO W-LIGNE
           ACCEPT W-LIGNE.
       2000-APPELER.
           EVALUATE W-MODULE
              WHEN 'MNT'
                 PERFORM 2100-MONTANT
              WHEN 'TYP'
                 MOVE W-SUITE TO STYP-ENTREE
                 CALL 'SPSOCTYP' USING STYP-PARMS
                 DISPLAY STYP-RC
              WHEN 'CTR'
                 PERFORM 2200-CONTRAT
              WHEN 'SEN'
                 MOVE W-SUITE TO SSEN-ENTREE
                 CALL 'SPSOCSEN' USING SSEN-PARMS
                 DISPLAY SSEN-RC
              WHEN 'CLO'
                 PERFORM 2300-CLOTURE
              WHEN 'SQL'
                 MOVE W-SUITE TO SSQL-RESULTAT
                 CALL 'SPSOCSQL' USING SSQL-RESULTAT
                 DISPLAY SSQL-RC
              WHEN 'ISO'
                 MOVE W-SUITE TO SISO-PARMS
                 CALL 'SPSOCISO' USING SISO-PARMS
                 DISPLAY SISO-COURTE SISO-LONGUE '.'
              WHEN OTHER
                 DISPLAY 'MODULE INCONNU'
                 SET W-FINI TO TRUE
           END-EVALUATE
           IF NOT W-FINI
              PERFORM 1000-LIRE
           END-IF.
       2100-MONTANT.
           MOVE W-MNT-FONCTION TO SMNT-FONCTION
           MOVE W-MNT-DEVISE   TO SMNT-DEVISE
           MOVE W-MNT-1        TO SMNT-MONTANT-1
           MOVE W-MNT-2        TO SMNT-MONTANT-2
           MOVE W-MNT-CALCUL   TO SMNT-CALCUL
           CALL 'SPSOCMNT' USING SMNT-PARMS
           MOVE SMNT-RESULTAT  TO W-RESULTAT
           DISPLAY SMNT-RC ' ' W-RESULTAT.
       2200-CONTRAT.
           MOVE W-CTR-FONCTION TO SCTR-FONCTION
           MOVE W-CTR-CONTRAT  TO SCTR-CONTRAT
           MOVE W-CTR-MAJEURE  TO SCTR-MAJEURE
           MOVE W-CTR-MONTANT  TO SCTR-MONTANT
           MOVE W-CTR-LIGNE    TO SCTR-LIGNE
           CALL 'SPSOCCTR' USING SCTR-PARMS
           DISPLAY SCTR-RC ' ' SCTR-CODE ' ' SCTR-ETAT.
       2300-CLOTURE.
           MOVE W-CLO-FONCTION  TO SCLO-FONCTION
           MOVE W-CLO-DEMANDEE  TO SCLO-DATE-DEMANDEE
           MOVE W-CLO-BANQUE    TO SCLO-BANQUE
           MOVE W-CLO-OUVERTE   TO SCLO-DATE-OUVERTE
           MOVE W-CLO-PASSE     TO SCLO-PASSE
           MOVE W-CLO-MANQUANTS TO SCLO-NB-MANQUANTS
           MOVE W-CLO-ENVOI     TO SCLO-DERNIER-ENVOI
           MOVE W-CLO-SUIVANTE  TO SCLO-DATE-SUIVANTE
           MOVE W-CLO-FIN       TO SCLO-FIN-CALENDRIER
           MOVE W-CLO-MINI      TO SCLO-JOURS-MINI
           CALL 'SPSOCCLO' USING SCLO-PARMS
           DISPLAY SCLO-RC ' ' SCLO-CODE.
