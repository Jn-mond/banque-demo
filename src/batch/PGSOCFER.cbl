       IDENTIFICATION DIVISION.
       PROGRAM-ID. PGSOCFER.
      *----------------------------------------------------------------*
      * SOCLE - FERMETURE DE LA JOURNEE, OUVERTURE DE LA SUIVANTE
      *
      * ENTREES : SOCCNX  CONNEXION : BASE (8), COMPTE (8), MOT DE
      *                   PASSE (64). COMPTE A ESPACES : SESSION
      *           SOCPRM  UN ENREGISTREMENT DE 80 : LA DATE A FERMER,
      *                   AAAAMMJJ, PUIS DES ESPACES
      * REGLES  : SOC-RG-01 A 05, 08, 17 ET 19
      * SOURCE  : CONCEPTION DU SOCLE, SECTION 7
      *
      * LA FERMETURE, L'OUVERTURE, L'ENVOI JOURNEE RESERVE ET LA FIN DU
      * PASSAGE SONT VALIDES ENSEMBLE. LE FICHIER JOURNEE EST ECRIT
      * ENSUITE, PAR PGSOCEMI.
      *
      * CODE RETOUR : 0 FERMEE OU DEJA FERMEE, 4 FERMEE MAIS LE
      *               CALENDRIER EST COURT, 12 REFUS OU ERREUR.
      *----------------------------------------------------------------*
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F-CNX  ASSIGN TO SOCCNX  ORGANIZATION IS SEQUENTIAL
                  FILE STATUS IS FS-CNX.
           SELECT F-PRM  ASSIGN TO SOCPRM  ORGANIZATION IS SEQUENTIAL
                  FILE STATUS IS FS-PRM.
       DATA DIVISION.
       FILE SECTION.
       FD  F-CNX  RECORDING MODE IS F BLOCK CONTAINS 0 RECORDS
                  RECORD CONTAINS 80 CHARACTERS.
       01  F-CNX-ENR.
           05 F-CNX-BASE            PIC X(8).
           05 F-CNX-COMPTE          PIC X(8).
           05 F-CNX-MOT-DE-PASSE    PIC X(64).
       FD  F-PRM  RECORDING MODE IS F BLOCK CONTAINS 0 RECORDS
                  RECORD CONTAINS 80 CHARACTERS.
       01  F-PRM-ENR.
           05 F-PRM-DATE            PIC X(8).
           05 F-PRM-RESERVE         PIC X(72).
       WORKING-STORAGE SECTION.
       01  FS-CNX                   PIC X(2).
       01  FS-PRM                   PIC X(2).
           88 FS-PRM-OK                      VALUE '00'.
           88 FS-PRM-FIN                     VALUE '10'.
       01  W-VERSION                PIC X(11) VALUE '00.01.00'.
       01  W-JOURS-MINI             PIC X(16) VALUE 'CAL-JOURS-MINI'.

      *    OU EN EST LE PASSAGE. IL NE REVIENT JAMAIS EN ORDRE.
       01  W-SITUATION              PIC X(1)  VALUE 'O'.
           88 W-EN-ORDRE                     VALUE 'O'.
           88 W-REFUSE                       VALUE 'R'.
           88 W-EN-ERREUR                    VALUE 'E'.
       01  W-CONNEXION              PIC X(1)  VALUE 'N'.
           88 W-CONNECTE                     VALUE 'O'.
       01  W-CODE                   PIC 9(2)  VALUE 0.
           88 W-CODE-ALERTE                  VALUE 04.
           88 W-CODE-ERREUR                  VALUE 12.
      *    MOTIF D'UN REFUS : L'UN DE CEUX-CI, OU LE COMPTE RENDU DE
      *    SPSOCCLO. LES NUMEROS SONT UNIQUES DANS LE SOCLE.
       01  W-MOTIF-RC               PIC 9(2)  VALUE 0.
           88 W-ENVOIS-EPUISES               VALUE 39.
           88 W-DATE-A-FERMER-KO             VALUE 66.
           88 W-JOURS-MINI-ABSENT            VALUE 67.

       01  W-PASSAGE                PIC 9(18) VALUE 0.
       01  W-LUS                    PIC 9(9)  VALUE 0.
       01  W-ECRITS                 PIC 9(9)  VALUE 0.
       01  W-DATE-A-FERMER          PIC X(8)  VALUE SPACES.
       01  W-CHIFFRES               PIC S9(4) COMP.
       01  W-JOURS-EXIGES           PIC 9(9).

       COPY CPSOCSQL.
       COPY CPSOCCNX.
       COPY CPSOCPAS.
       COPY CPSOCJOU.
       COPY CPSOCCAL.
       COPY CPSOCPAR.
       COPY CPSOCENV.
       COPY CPSOCCLO.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           PERFORM 1000-COMMENCER
           IF W-EN-ORDRE
              PERFORM 2000-FAIRE-LE-PASSAGE
              IF NOT W-EN-ORDRE
                 PERFORM 8000-ANNULER
              END-IF
           END-IF
           IF W-CONNECTE
              PERFORM 8900-DECONNECTER
           END-IF
           MOVE W-CODE TO RETURN-CODE
           GOBACK.

      *----------------------------------------------------------------*
      * 1. CONNEXION, ET DEBUT DU PASSAGE VALIDE A PART (SOC-RG-19)
      *----------------------------------------------------------------*
       1000-COMMENCER.
           PERFORM 1100-LIRE-LA-CONNEXION
           IF W-EN-ORDRE
              SET SCNX-CONNECTER TO TRUE
              PERFORM 9100-APPELER-CNX
              IF W-EN-ORDRE
                 SET W-CONNECTE TO TRUE
              ELSE
                 DISPLAY 'PGSOCFER - CONNEXION REFUSEE, CAUSE '
                         SCNX-MOTIF
              END-IF
           END-IF
           IF W-EN-ORDRE
              SET SPAS-DEBUTER TO TRUE
              MOVE 'PGSOCFER' TO SPAS-TRAIT
              MOVE W-VERSION  TO SPAS-VERSION
              CALL 'DASOCPAS' USING SPAS-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
              MOVE SPAS-NUMERO TO W-PASSAGE
           END-IF
           IF W-EN-ORDRE
              SET SCNX-VALIDER TO TRUE
              PERFORM 9100-APPELER-CNX
           END-IF.

       1100-LIRE-LA-CONNEXION.
           OPEN INPUT F-CNX
           IF FS-CNX = '00'
              READ F-CNX
              IF FS-CNX = '00'
                 MOVE F-CNX-BASE         TO SCNX-BASE
                 MOVE F-CNX-COMPTE       TO SCNX-COMPTE
                 MOVE F-CNX-MOT-DE-PASSE TO SCNX-MOT-DE-PASSE
                 MOVE SPACES             TO F-CNX-ENR
              ELSE
                 SET W-EN-ERREUR TO TRUE
              END-IF
              CLOSE F-CNX
           ELSE
              SET W-EN-ERREUR TO TRUE
           END-IF
           IF W-EN-ORDRE AND SCNX-BASE = SPACES
              SET W-EN-ERREUR TO TRUE
           END-IF
           IF W-EN-ERREUR
              SET W-CODE-ERREUR TO TRUE
              DISPLAY 'PGSOCFER - SOCCNX ABSENT OU SANS BASE'
           END-IF.

       2000-FAIRE-LE-PASSAGE.
           PERFORM 3000-LIRE-LA-DATE-A-FERMER
           IF W-EN-ORDRE
              PERFORM 4000-SITUER-LA-DATE
           END-IF
           IF W-EN-ORDRE AND NOT SCLO-DEJA-FERMEE
              PERFORM 5000-CONTROLER-LA-JOURNEE
              IF W-EN-ORDRE
                 PERFORM 6000-FERMER-ET-OUVRIR
              END-IF
           END-IF
           IF W-EN-ORDRE
              PERFORM 7000-TERMINER
           END-IF.

      *----------------------------------------------------------------*
      * 3. UN SEUL ENREGISTREMENT, ET RIEN APRES LA DATE
      *----------------------------------------------------------------*
       3000-LIRE-LA-DATE-A-FERMER.
           OPEN INPUT F-PRM
           IF FS-PRM-OK
              READ F-PRM
              IF FS-PRM-OK
                 ADD 1 TO W-LUS
                 MOVE F-PRM-DATE TO W-DATE-A-FERMER
                 IF F-PRM-RESERVE = SPACES
                    READ F-PRM
                 END-IF
              ELSE
                 MOVE SPACES TO FS-PRM
              END-IF
              IF NOT FS-PRM-FIN
                 PERFORM 3900-REFUSER-LE-FICHIER
              END-IF
              CLOSE F-PRM
           ELSE
              PERFORM 3900-REFUSER-LE-FICHIER
           END-IF.

       3900-REFUSER-LE-FICHIER.
           SET W-DATE-A-FERMER-KO TO TRUE
           PERFORM 9800-REFUSER.

      *----------------------------------------------------------------*
      * 4 A 6. JOURNEE VERROUILLEE, PUIS DATE COMPAREE
      *----------------------------------------------------------------*
       4000-SITUER-LA-DATE.
           SET SJOU-VERROUILLER TO TRUE
           PERFORM 9400-APPELER-JOU
           MOVE SPACES TO SCLO-PARMS
           MOVE W-DATE-A-FERMER TO SCLO-DATE-DEMANDEE
           IF SSQL-OK
              SET SCLO-BANQUE-OUVERTE TO TRUE
              MOVE SJOU-DATE TO SCLO-DATE-OUVERTE
           END-IF
           IF W-EN-ORDRE
              PERFORM 4100-APPELER-SITUER
           END-IF
           IF W-EN-ORDRE AND SCLO-AUTRE-DATE
              PERFORM 4200-CHERCHER-UNE-FERMEE
           END-IF
           IF W-EN-ORDRE AND NOT SCLO-OK AND NOT SCLO-DEJA-FERMEE
              PERFORM 9810-REFUSER-LA-FERMETURE
           END-IF.

       4100-APPELER-SITUER.
           SET SCLO-SITUER TO TRUE
           CALL 'SPSOCCLO' USING SCLO-PARMS.

       4200-CHERCHER-UNE-FERMEE.
           SET SJOU-CHERCHER-FERMEE TO TRUE
           MOVE W-DATE-A-FERMER TO SJOU-DATE
           PERFORM 9400-APPELER-JOU
           IF W-EN-ORDRE AND SSQL-OK
              SET SCLO-DEJA-PARMI-FERMEES TO TRUE
              PERFORM 4100-APPELER-SITUER
           END-IF.

      *----------------------------------------------------------------*
      * 7 ET 8. TOUT CE QUI EMPECHE DE FERMER
      *----------------------------------------------------------------*
       5000-CONTROLER-LA-JOURNEE.
           PERFORM 5100-NOMMER-LES-MANQUANTS
           IF W-EN-ORDRE
              PERFORM 5200-LIRE-LE-DERNIER-ENVOI
           END-IF
           IF W-EN-ORDRE
              PERFORM 5300-CHERCHER-LE-JOUR-SUIVANT
           END-IF
           IF W-EN-ORDRE
              PERFORM 5400-LIRE-LA-DUREE-MINIMALE
           END-IF
           IF W-EN-ORDRE
              SET SCAL-DERNIER-CONNU TO TRUE
              PERFORM 9200-APPELER-CAL
              MOVE SCAL-TROUVEE TO SCLO-FIN-CALENDRIER
           END-IF
           IF W-EN-ORDRE
              SET SCLO-CONCLURE TO TRUE
              CALL 'SPSOCCLO' USING SCLO-PARMS
              EVALUATE TRUE
                 WHEN SCLO-OK
                    CONTINUE
                 WHEN SCLO-CALENDRIER-COURT
                    SET W-CODE-ALERTE TO TRUE
                    DISPLAY 'PGSOCFER - CALENDRIER COURT : DERNIER '
                            'JOUR ' SCLO-FIN-CALENDRIER
                 WHEN OTHER
                    PERFORM 9810-REFUSER-LA-FERMETURE
              END-EVALUATE
           END-IF.

      *    TOUS SONT NOMMES, PAS SEULEMENT LE PREMIER (SOC-RG-05).
       5100-NOMMER-LES-MANQUANTS.
           MOVE 0 TO SCLO-NB-MANQUANTS
           MOVE SPACES            TO SPAS-TRAIT
           MOVE SCLO-DATE-OUVERTE TO SPAS-DATE
           PERFORM 5110-CHERCHER-UN-MANQUANT
           PERFORM UNTIL SSQL-AUCUNE-LIGNE OR NOT W-EN-ORDRE
              ADD 1 TO SCLO-NB-MANQUANTS
              EVALUATE TRUE
                 WHEN SPAS-ABSENT
                    DISPLAY 'PGSOCFER - MANQUE ' SPAS-TRAIT ', ABSENT'
                 WHEN SPAS-SANS-FIN
                    DISPLAY 'PGSOCFER - MANQUE ' SPAS-TRAIT
                            ', SANS FIN, PASSAGE ' SPAS-NUMERO
                 WHEN SPAS-A-REFAIRE
                    DISPLAY 'PGSOCFER - MANQUE ' SPAS-TRAIT
                            ', A REFAIRE, PASSAGE ' SPAS-NUMERO
                 WHEN OTHER
                    DISPLAY 'PGSOCFER - MANQUE ' SPAS-TRAIT
                            ', CODE ' SPAS-CODE
                            ', PASSAGE ' SPAS-NUMERO
              END-EVALUATE
              PERFORM 5110-CHERCHER-UN-MANQUANT
           END-PERFORM.

       5110-CHERCHER-UN-MANQUANT.
           SET SPAS-MANQUANT-SUIVANT TO TRUE
           CALL 'DASOCPAS' USING SPAS-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT.

       5200-LIRE-LE-DERNIER-ENVOI.
           SET SENV-LIRE-DERNIER TO TRUE
           MOVE 'JOURNEE' TO SENV-CONTRAT
           MOVE 'SOC'     TO SENV-EMETTEUR
           CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT
           IF SSQL-OK AND SENV-EST-ECRIT
              SET SCLO-ENVOI-ECRIT TO TRUE
           END-IF.

       5300-CHERCHER-LE-JOUR-SUIVANT.
           SET SCAL-OUVRABLE-SUIVANT TO TRUE
           MOVE SCLO-DATE-OUVERTE TO SCAL-DATE
           PERFORM 9200-APPELER-CAL
           IF SSQL-OK
              MOVE SCAL-TROUVEE TO SCLO-DATE-SUIVANTE
           END-IF.

      *    LA VALEUR EN VIGUEUR LE JOUR QUI S'OUVRE (SOC-RG-08).
       5400-LIRE-LA-DUREE-MINIMALE.
           SET SPAR-LIRE-EN-VIGUEUR TO TRUE
           MOVE W-JOURS-MINI TO SPAR-CODE
           IF SCLO-DATE-SUIVANTE = SPACES
              MOVE SCLO-DATE-OUVERTE  TO SPAR-DATE
           ELSE
              MOVE SCLO-DATE-SUIVANTE TO SPAR-DATE
           END-IF
           CALL 'DASOCPAR' USING SPAR-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT
           IF SSQL-OK
      *       VALEUR CONTROLEE PAR SPSOCTYP : RIEN QUE DES CHIFFRES.
              MOVE 0 TO W-CHIFFRES
              INSPECT SPAR-VALEUR TALLYING W-CHIFFRES
                 FOR CHARACTERS BEFORE INITIAL SPACE
              MOVE SPAR-VALEUR (1:W-CHIFFRES) TO W-JOURS-EXIGES
              MOVE W-JOURS-EXIGES TO SCLO-JOURS-MINI
           END-IF
           IF SSQL-AUCUNE-LIGNE
              SET W-JOURS-MINI-ABSENT TO TRUE
              PERFORM 9800-REFUSER
           END-IF.

      *----------------------------------------------------------------*
      * 9. LA JOURNEE FERME, LA SUIVANTE S'OUVRE, SON ENVOI EST RESERVE
      *----------------------------------------------------------------*
       6000-FERMER-ET-OUVRIR.
           SET SJOU-AVANCER TO TRUE
           MOVE SCLO-DATE-OUVERTE  TO SJOU-DATE
           MOVE SCLO-DATE-SUIVANTE TO SJOU-SUIVANTE
           MOVE W-PASSAGE          TO SJOU-PASSAGE
           CALL 'DASOCJOU' USING SJOU-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT
           ADD 2 TO W-ECRITS
           IF W-EN-ORDRE
              ADD 1 TO SENV-NUMERO
                 ON SIZE ERROR
                    SET W-ENVOIS-EPUISES TO TRUE
                    PERFORM 9800-REFUSER
              END-ADD
           END-IF
           IF W-EN-ORDRE
              SET SENV-ENREGISTRER TO TRUE
              MOVE SCLO-DATE-SUIVANTE TO SENV-DATE
              MOVE SPACES             TO SENV-EMPREINTE
              MOVE W-PASSAGE          TO SENV-PASSAGE
              CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
              ADD 1 TO W-ECRITS
           END-IF.

       7000-TERMINER.
           PERFORM 8100-ECRIRE-LA-FIN
           IF W-EN-ORDRE
              SET SCNX-VALIDER TO TRUE
              PERFORM 9100-APPELER-CNX
           END-IF
           IF W-EN-ORDRE
              IF SCLO-DEJA-FERMEE
                 DISPLAY 'PGSOCFER - CODE ' W-CODE ', ' W-DATE-A-FERMER
                         ' DEJA FERMEE, RIEN N''A CHANGE'
              ELSE
                 DISPLAY 'PGSOCFER - CODE ' W-CODE ', ' W-DATE-A-FERMER
                         ' FERMEE, ' SCLO-DATE-SUIVANTE ' OUVERTE'
              END-IF
           END-IF.

      *----------------------------------------------------------------*
      * 8. REFUS OU ERREUR : RIEN NE RESTE, SAUF LA TRACE
      *----------------------------------------------------------------*
       8000-ANNULER.
           MOVE 0 TO W-ECRITS
           SET SCNX-ANNULER TO TRUE
           CALL 'DASOCCNX' USING SCNX-PARMS SSQL-RESULTAT
           IF SSQL-OK
              PERFORM 8100-ECRIRE-LA-FIN
           END-IF
           IF SSQL-OK
              SET SCNX-VALIDER TO TRUE
              CALL 'DASOCCNX' USING SCNX-PARMS SSQL-RESULTAT
           END-IF
           IF NOT SSQL-OK
              PERFORM 9900-SIGNALER-L-ERREUR
              DISPLAY 'PGSOCFER - PASSAGE ' W-PASSAGE ' SANS FIN'
           END-IF.
       8100-ECRIRE-LA-FIN.
           SET SPAS-FINIR TO TRUE
           MOVE W-PASSAGE TO SPAS-NUMERO
           MOVE W-CODE   TO SPAS-CODE
           MOVE W-LUS    TO SPAS-LUS
           MOVE W-ECRITS TO SPAS-ECRITS
           CALL 'DASOCPAS' USING SPAS-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT.

      *    CE QUI EST VALIDE LE RESTE : UNE DECONNEXION MANQUEE EST
      *    SIGNALEE, ET NE CHANGE PAS LE CODE RETOUR.
       8900-DECONNECTER.
           SET SCNX-DECONNECTER TO TRUE
           CALL 'DASOCCNX' USING SCNX-PARMS SSQL-RESULTAT
           IF NOT SSQL-OK
              DISPLAY 'PGSOCFER - DECONNEXION MANQUEE, SQLCODE '
                      SSQL-CODE
           END-IF.

      *----------------------------------------------------------------*
      * 9. COMPTES RENDUS
      *----------------------------------------------------------------*
       9000-EXIGER-FAIT.
           IF NOT SSQL-OK
              PERFORM 9900-SIGNALER-L-ERREUR
           END-IF.

       9010-ADMETTRE-ABSENT.
           IF NOT SSQL-OK AND NOT SSQL-AUCUNE-LIGNE
              PERFORM 9900-SIGNALER-L-ERREUR
           END-IF.

       9100-APPELER-CNX.
           CALL 'DASOCCNX' USING SCNX-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT.

       9200-APPELER-CAL.
           CALL 'DASOCCAL' USING SCAL-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT.

       9400-APPELER-JOU.
           CALL 'DASOCJOU' USING SJOU-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT.

       9800-REFUSER.
           SET W-REFUSE TO TRUE
           SET W-CODE-ERREUR TO TRUE
           DISPLAY 'PGSOCFER - REFUS, MOTIF ' W-MOTIF-RC ', DATE '
                   W-DATE-A-FERMER.

       9810-REFUSER-LA-FERMETURE.
           MOVE SCLO-RC TO W-MOTIF-RC
           PERFORM 9800-REFUSER.

       9900-SIGNALER-L-ERREUR.
           SET W-EN-ERREUR TO TRUE
           SET W-CODE-ERREUR TO TRUE
           DISPLAY 'PGSOCFER - ERREUR DE LA BASE, SQLCODE ' SSQL-CODE
                   ', SQLSTATE ' SSQL-ETAT.
