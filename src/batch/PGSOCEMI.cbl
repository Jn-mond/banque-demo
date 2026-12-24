       IDENTIFICATION DIVISION.
       PROGRAM-ID. PGSOCEMI.
      *----------------------------------------------------------------*
      * SOCLE - ECRITURE DES FICHIERS JOURNEE ET CALENDRIER
      *
      * ENTREE  : SOCCNX  CONNEXION : BASE (8), COMPTE (8), MOT DE
      *                   PASSE (64). COMPTE A ESPACES : SESSION
      * SORTIES : SOCCAL  CONTRAT CALENDRIER 1.0
      *           SOCJOU  CONTRAT JOURNEE 1.0
      * REGLES  : SOC-RG-03, 04, 15, 17 ET 19
      * SOURCE  : CONCEPTION DU SOCLE, SECTIONS 7 ET 8
      *
      * CHAQUE FICHIER REDIT LE DERNIER ENVOI RESERVE DE SON CONTRAT.
      * IL EST IDENTIQUE A CHAQUE RELANCE. SANS ENVOI, PAS DE FICHIER.
      * UN FICHIER NE VAUT QUE SI LE CODE RETOUR EST 0 : LE LANCEUR LUI
      * DONNE ALORS SON NOM DEFINITIF.
      *
      * CODE RETOUR : 0 FAIT, 12 REFUS OU ERREUR.
      *----------------------------------------------------------------*
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F-CNX  ASSIGN TO SOCCNX  ORGANIZATION IS SEQUENTIAL
                  FILE STATUS IS FS-CNX.
           SELECT F-CAL  ASSIGN TO SOCCAL  ORGANIZATION IS SEQUENTIAL
                  FILE STATUS IS FS-SORTIE.
           SELECT F-JOU  ASSIGN TO SOCJOU  ORGANIZATION IS SEQUENTIAL
                  FILE STATUS IS FS-SORTIE.
       DATA DIVISION.
       FILE SECTION.
       FD  F-CNX  RECORDING MODE IS F BLOCK CONTAINS 0 RECORDS
                  RECORD CONTAINS 80 CHARACTERS.
       01  F-CNX-ENR.
           05 F-CNX-BASE            PIC X(8).
           05 F-CNX-COMPTE          PIC X(8).
           05 F-CNX-MOT-DE-PASSE    PIC X(64).
       FD  F-CAL  RECORDING MODE IS F BLOCK CONTAINS 0 RECORDS
                  RECORD CONTAINS 80 CHARACTERS.
       01  F-CAL-ENR                PIC X(80).
       FD  F-JOU  RECORDING MODE IS F BLOCK CONTAINS 0 RECORDS
                  RECORD CONTAINS 80 CHARACTERS.
       01  F-JOU-ENR                PIC X(80).
       WORKING-STORAGE SECTION.
       01  FS-CNX                   PIC X(2).
      *    UN SEUL FICHIER EST OUVERT A LA FOIS
       01  FS-SORTIE                PIC X(2).
           88 FS-SORTIE-OK                   VALUE '00'.
       01  W-VERSION                PIC X(11) VALUE '00.01.00'.
       01  W-PREMIERE-DATE          PIC X(8)  VALUE '00010101'.

      *    OU EN EST LE PASSAGE. IL NE REVIENT JAMAIS EN ORDRE.
       01  W-SITUATION              PIC X(1)  VALUE 'O'.
           88 W-EN-ORDRE                     VALUE 'O'.
           88 W-REFUSE                       VALUE 'R'.
           88 W-EN-ERREUR                    VALUE 'E'.
       01  W-CONNEXION              PIC X(1)  VALUE 'N'.
           88 W-CONNECTE                     VALUE 'O'.
       01  W-CODE                   PIC 9(2)  VALUE 0.
           88 W-CODE-ERREUR                  VALUE 12.
      *    LES NUMEROS DE MOTIF SONT UNIQUES DANS LE SOCLE.
       01  W-MOTIF-RC               PIC 9(2)  VALUE 0.
           88 W-SORTIE-KO                    VALUE 62.
           88 W-SANS-JOUR-PRECEDENT          VALUE 37.

       01  W-PASSAGE                PIC 9(18) VALUE 0.
       01  W-LUS                    PIC 9(9)  VALUE 0.
       01  W-ECRITS                 PIC 9(9)  VALUE 0.
       01  W-CONTRAT                PIC X(10).
           88 W-CALENDRIER                   VALUE 'CALENDRIER'.
           88 W-JOURNEE                      VALUE 'JOURNEE'.
      *    ENREGISTREMENTS DU FICHIER, SANS L'EN-TETE NI LA FIN
       01  W-NOMBRE                 PIC 9(9).
       01  W-LIGNE                  PIC X(80).

       COPY CPSOCSQL.
       COPY CPSOCCNX.
       COPY CPSOCPAS.
       COPY CPSOCJOU.
       COPY CPSOCCAL.
       COPY CPSOCENV.
       COPY CPSOCETE.
       COPY CPSOCEFI.
       COPY CPSOCECA.
       COPY CPSOCEJO.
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
                 DISPLAY 'PGSOCEMI - CONNEXION REFUSEE, CAUSE '
                         SCNX-MOTIF
              END-IF
           END-IF
           IF W-EN-ORDRE
              SET SPAS-DEBUTER TO TRUE
              MOVE 'PGSOCEMI' TO SPAS-TRAIT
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
              DISPLAY 'PGSOCEMI - SOCCNX ABSENT OU SANS BASE'
           END-IF.

       2000-FAIRE-LE-PASSAGE.
           PERFORM 3000-RETENIR-LA-JOURNEE
           IF W-EN-ORDRE
              SET W-CALENDRIER TO TRUE
              PERFORM 4000-EMETTRE-LE-CONTRAT
           END-IF
           IF W-EN-ORDRE
              SET W-JOURNEE TO TRUE
              PERFORM 4000-EMETTRE-LE-CONTRAT
           END-IF
           IF W-EN-ORDRE
              PERFORM 7000-TERMINER
           END-IF.

      *    NI FERMETURE NI ACTION SENSIBLE JUSQU'A LA FIN. MEME SANS
      *    LIGNE, AVANT LA PREMIERE OUVERTURE, LA LECTURE GARDE UN
      *    VERROU D'INTENTION : UN VERROU EXCLUSIF DOIT L'ATTENDRE.
       3000-RETENIR-LA-JOURNEE.
           SET SJOU-RETENIR TO TRUE
           CALL 'DASOCJOU' USING SJOU-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT.

      *----------------------------------------------------------------*
      * LE DERNIER ENVOI D'UN CONTRAT, REECRIT DEPUIS LA BASE
      *----------------------------------------------------------------*
       4000-EMETTRE-LE-CONTRAT.
           SET SENV-LIRE-DERNIER TO TRUE
           MOVE W-CONTRAT TO SENV-CONTRAT
           MOVE 'SOC'     TO SENV-EMETTEUR
           CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT
           IF SSQL-OK
              PERFORM 5000-ECRIRE-LE-FICHIER
              IF W-EN-ORDRE AND NOT SENV-EST-ECRIT
                 SET SENV-NOTER-ECRIT TO TRUE
                 MOVE W-PASSAGE TO SENV-PASSAGE
                 CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
                 PERFORM 9000-EXIGER-FAIT
              END-IF
              IF W-EN-ORDRE
                 DISPLAY 'PGSOCEMI - ' W-CONTRAT ', ENVOI ' SENV-NUMERO
                         ', DATE ' SENV-DATE ', NOMBRE ' W-NOMBRE
              END-IF
           END-IF.

      *    UN DISQUE PLEIN PEUT N'ETRE VU QU'A LA FERMETURE DU FICHIER.
       5000-ECRIRE-LE-FICHIER.
           MOVE 0 TO W-NOMBRE
           IF W-CALENDRIER
              OPEN OUTPUT F-CAL
           ELSE
              OPEN OUTPUT F-JOU
           END-IF
           PERFORM 5900-EXIGER-LA-SORTIE
           IF W-EN-ORDRE
              PERFORM 5100-ECRIRE-L-EN-TETE
              IF W-EN-ORDRE
                 IF W-CALENDRIER
                    PERFORM 5200-ECRIRE-LES-JOURS
                 ELSE
                    PERFORM 5300-ECRIRE-LA-JOURNEE
                 END-IF
              END-IF
              IF W-EN-ORDRE
                 PERFORM 5400-ECRIRE-LA-FIN
              END-IF
              IF W-CALENDRIER
                 CLOSE F-CAL
              ELSE
                 CLOSE F-JOU
              END-IF
              IF W-EN-ORDRE
                 PERFORM 5900-EXIGER-LA-SORTIE
              END-IF
           END-IF.

      *    LA DATE EST CELLE DE L'ENVOI, ET NON CELLE DU PASSAGE.
       5100-ECRIRE-L-EN-TETE.
           MOVE '0'           TO SETE-TYPE
           MOVE W-CONTRAT     TO SETE-CONTRAT
           MOVE '01.00'       TO SETE-VERSION
           MOVE SENV-EMETTEUR TO SETE-EMETTEUR
           MOVE SENV-DATE     TO SETE-DATE
           MOVE SENV-NUMERO   TO SETE-NUMERO
           MOVE SETE-EN-TETE  TO W-LIGNE
           PERFORM 5800-ECRIRE-UNE-LIGNE.

       5200-ECRIRE-LES-JOURS.
           MOVE W-PREMIERE-DATE TO SCAL-DATE
           PERFORM 5210-LIRE-LE-JOUR-SUIVANT
           PERFORM UNTIL SSQL-AUCUNE-LIGNE OR NOT W-EN-ORDRE
              ADD 1 TO W-LUS
              ADD 1 TO W-NOMBRE
              SET SECA-EST-JOUR TO TRUE
              MOVE SCAL-TROUVEE TO SECA-DATE
              MOVE SCAL-OUVRE   TO SECA-OUVRE
              MOVE SECA-ENR     TO W-LIGNE
              PERFORM 5800-ECRIRE-UNE-LIGNE
              IF W-EN-ORDRE
                 MOVE SCAL-TROUVEE TO SCAL-DATE
                 PERFORM 5210-LIRE-LE-JOUR-SUIVANT
              END-IF
           END-PERFORM.

       5210-LIRE-LE-JOUR-SUIVANT.
           SET SCAL-CONNU-SUIVANT TO TRUE
           PERFORM 9200-APPELER-CAL.

      *    LE JOUR PRECEDENT EST TOUJOURS CONNU : LA PREMIERE OUVERTURE
      *    L'EXIGE. LE SUIVANT PEUT MANQUER, LE DERNIER JOUR DU
      *    CALENDRIER ; UN AUTRE ENVOI LE DIRA.
       5300-ECRIRE-LA-JOURNEE.
           SET SEJO-EST-JOURNEE TO TRUE
           MOVE SENV-DATE TO SEJO-OUVERTE
           MOVE SENV-DATE TO SCAL-DATE
           SET SCAL-OUVRABLE-PRECEDENT TO TRUE
           PERFORM 9200-APPELER-CAL
           MOVE SCAL-TROUVEE TO SEJO-PRECEDENTE
           IF SSQL-AUCUNE-LIGNE
              SET W-SANS-JOUR-PRECEDENT TO TRUE
              PERFORM 9800-REFUSER
           END-IF
           IF W-EN-ORDRE
              SET SCAL-OUVRABLE-SUIVANT TO TRUE
              PERFORM 9200-APPELER-CAL
              MOVE SCAL-TROUVEE TO SEJO-SUIVANTE
              IF SSQL-AUCUNE-LIGNE
                 SET SEJO-SUIVANTE-INCONNUE TO TRUE
              END-IF
           END-IF
           IF W-EN-ORDRE
              ADD 1 TO W-LUS
              ADD 1 TO W-NOMBRE
              MOVE SEJO-ENR TO W-LIGNE
              PERFORM 5800-ECRIRE-UNE-LIGNE
           END-IF.

       5400-ECRIRE-LA-FIN.
           MOVE '9'      TO SEFI-TYPE
           MOVE W-NOMBRE TO SEFI-NOMBRE
           MOVE 0        TO SEFI-TOTAL
           MOVE SEFI-FIN TO W-LIGNE
           PERFORM 5800-ECRIRE-UNE-LIGNE.

       5800-ECRIRE-UNE-LIGNE.
           IF W-CALENDRIER
              WRITE F-CAL-ENR FROM W-LIGNE
           ELSE
              WRITE F-JOU-ENR FROM W-LIGNE
           END-IF
           PERFORM 5900-EXIGER-LA-SORTIE
           ADD 1 TO W-ECRITS.

       5900-EXIGER-LA-SORTIE.
           IF NOT FS-SORTIE-OK
              DISPLAY 'PGSOCEMI - ' W-CONTRAT ', FILE STATUS ' FS-SORTIE
              SET W-SORTIE-KO TO TRUE
              PERFORM 9800-REFUSER
           END-IF.

       7000-TERMINER.
           PERFORM 8100-ECRIRE-LA-FIN
           IF W-EN-ORDRE
              SET SCNX-VALIDER TO TRUE
              PERFORM 9100-APPELER-CNX
           END-IF
           IF W-EN-ORDRE
              DISPLAY 'PGSOCEMI - CODE ' W-CODE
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
              DISPLAY 'PGSOCEMI - PASSAGE ' W-PASSAGE ' SANS FIN'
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
              DISPLAY 'PGSOCEMI - DECONNEXION MANQUEE, SQLCODE '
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

       9800-REFUSER.
           SET W-REFUSE TO TRUE
           SET W-CODE-ERREUR TO TRUE
           DISPLAY 'PGSOCEMI - REFUS, MOTIF ' W-MOTIF-RC.

       9900-SIGNALER-L-ERREUR.
           SET W-EN-ERREUR TO TRUE
           SET W-CODE-ERREUR TO TRUE
           DISPLAY 'PGSOCEMI - ERREUR DE LA BASE, SQLCODE ' SSQL-CODE
                   ', SQLSTATE ' SSQL-ETAT.
