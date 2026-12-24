       IDENTIFICATION DIVISION.
       PROGRAM-ID. PGSOCACT.
      *----------------------------------------------------------------*
      * SOCLE - ACTION SENSIBLE : DEMANDE D'UN AGENT, OU VALIDATION PAR
      *         UN AUTRE AGENT, QUI L'APPLIQUE
      *
      * ENTREES : SOCCNX  CONNEXION : BASE (8), COMPTE (8), MOT DE
      *                   PASSE (64). COMPTE A ESPACES : SESSION
      *           SOCDEM  CONTRAT DEMANDE 1.0, UNE SEULE ACTION
      * REGLES  : SOC-RG-01, 02, 07 A 09, 11 A 19
      * SOURCE  : CONCEPTION DU SOCLE, SECTIONS 7 ET 8
      *
      * TOUT EST FAIT DANS UNE TRANSACTION. UN REFUS OU UNE ERREUR
      * ANNULE TOUT ; SEULS LE DEBUT, LE MOTIF ET LA FIN RESTENT.
      * LA REFERENCE N'EST AFFICHEE QU'UNE FOIS VALIDEE DANS LA BASE.
      *
      * CODE RETOUR : 0 FAIT OU DEJA FAIT, 4 FAIT AVEC UNE ALERTE,
      *               12 REFUS OU ERREUR, 16 NOMBRE OU TOTAL FAUX.
      *----------------------------------------------------------------*
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F-CNX  ASSIGN TO SOCCNX  ORGANIZATION IS SEQUENTIAL
                  FILE STATUS IS FS-CNX.
           SELECT F-DEM  ASSIGN TO SOCDEM  ORGANIZATION IS SEQUENTIAL
                  FILE STATUS IS FS-DEM.
       DATA DIVISION.
       FILE SECTION.
       FD  F-CNX  RECORDING MODE IS F BLOCK CONTAINS 0 RECORDS
                  RECORD CONTAINS 80 CHARACTERS.
       01  F-CNX-ENR.
           05 F-CNX-BASE            PIC X(8).
           05 F-CNX-COMPTE          PIC X(8).
           05 F-CNX-MOT-DE-PASSE    PIC X(64).
       FD  F-DEM  RECORDING MODE IS F BLOCK CONTAINS 0 RECORDS
                  RECORD CONTAINS 120 CHARACTERS.
           COPY CPSOCDEM.
       WORKING-STORAGE SECTION.
       01  FS-CNX                   PIC X(2).
       01  FS-DEM                   PIC X(2).
           88 FS-DEM-OK                      VALUE '00'.
           88 FS-DEM-FIN                     VALUE '10'.
       01  W-VERSION                PIC X(11) VALUE '00.01.00'.
       01  W-PREMIERE-DATE          PIC X(8)  VALUE '00010101'.
       01  W-JOURS-MINI             PIC X(16) VALUE 'CAL-JOURS-MINI'.

      *    OU EN EST LE PASSAGE. IL NE REVIENT JAMAIS EN ORDRE.
       01  W-SITUATION              PIC X(1)  VALUE 'O'.
           88 W-EN-ORDRE                     VALUE 'O'.
           88 W-REFUSE                       VALUE 'R'.
           88 W-EN-ERREUR                    VALUE 'E'.
       01  W-CONNEXION              PIC X(1)  VALUE 'N'.
           88 W-CONNECTE                     VALUE 'O'.
       01  W-CODE                   PIC 9(2)  VALUE 0.
           88 W-CODE-NORMAL                  VALUE 00.
           88 W-CODE-ALERTE                  VALUE 04.
           88 W-CODE-ERREUR                  VALUE 12.
      *    MOTIF D'UN REFUS : L'UN DE CEUX-CI, OU LE COMPTE RENDU D'UN
      *    SOUS-PROGRAMME. LES NUMEROS SONT UNIQUES DANS LE SOCLE.
       01  W-MOTIF-RC               PIC 9(2)  VALUE 0.
           88 W-FICHIER-KO                   VALUE 17.
           88 W-ACTION-ABSENTE               VALUE 18.
           88 W-ENREGISTREMENT-KO            VALUE 19.
           88 W-NOMBRE-DE-DETAILS-KO         VALUE 20.
           88 W-REFERENCE-KO                 VALUE 21.
           88 W-ENVOI-MANQUANT               VALUE 22.
           88 W-ENVOI-DIFFERENT              VALUE 23.
           88 W-CLE-DEJA-PRISE               VALUE 24.
           88 W-DEJA-VALIDEE                 VALUE 25.
           88 W-DETAIL-EN-DOUBLE             VALUE 26.
           88 W-CALENDRIER-TROUE             VALUE 27.
           88 W-ENVOI-NON-ECRIT              VALUE 28.
           88 W-PARAMETRE-INCONNU            VALUE 29.
           88 W-VALEUR-DEJA-LA               VALUE 30.
           88 W-VALEUR-ABSENTE               VALUE 35.
           88 W-PERIODE-KO                   VALUE 36.
           88 W-SANS-JOUR-PRECEDENT          VALUE 37.
           88 W-SANS-JOUR-SUIVANT            VALUE 38.
           88 W-ENVOIS-EPUISES               VALUE 39.

      *    L'ENVOI RECU
       01  W-ENVOI.
           05 W-EMPREINTE           PIC X(64) VALUE SPACES.
           05 W-ATTENDU             PIC 9(10).
           05 W-RECEPTION           PIC X(1)  VALUE 'N'.
              88 W-DEJA-PRIS                 VALUE 'O'.
           05 W-LUS                 PIC 9(9)  VALUE 0.
           05 W-ECRITS              PIC 9(9)  VALUE 0.

      *    LA BANQUE
       01  W-BANQUE                 PIC X(1).
           88 W-BANQUE-OUVERTE               VALUE 'O'.
           88 W-BANQUE-NEUVE                 VALUE 'N'.
      *    00010101 AVANT LA PREMIERE OUVERTURE
       01  W-DATE-OUVERTE           PIC X(8).

      *    L'ACTION
       01  W-NB-ACTIONS             PIC 9(9)  VALUE 0.
       01  W-ACTION                 VALUE SPACES.
           05 W-ETAPE               PIC X(1).
              88 W-DEMANDE                   VALUE 'D'.
              88 W-VALIDATION                VALUE 'V'.
           05 W-GENRE               PIC X(3).
              88 W-CALENDRIER                VALUE 'CAL'.
              88 W-PARAMETRE                 VALUE 'PAR'.
              88 W-TRAITEMENT                VALUE 'ATT'.
              88 W-OUVERTURE                 VALUE 'OUV'.
           05 W-AGENT               PIC X(6).
           05 W-CLE                 PIC X(35).
           05 W-REFERENCE           PIC X(21).
       01  W-DEMANDEUR              PIC X(6)  VALUE SPACES.
      *    A ESPACES S'IL N'Y A PAS DE JOUR SUIVANT
       01  W-SUIVANT-AVANT          PIC X(8)  VALUE SPACES.
       01  W-REJEU                  PIC X(1)  VALUE 'N'.
           88 W-DEJA-FAITE                   VALUE 'O'.

      *    SES DETAILS : 5000 AU PLUS, POUR 4000 JOURS DE CALENDRIER
       01  W-DETAILS-MAXI           PIC 9(9)  COMP VALUE 5000.
       01  W-NB-DETAILS             PIC 9(9)  COMP VALUE 0.
       01  W-DETAILS.
           05 W-DETAIL OCCURS 5000 TIMES INDEXED BY IX-DET IX-AVANT.
              10 W-DET-CLE.
                 15 W-DET-SENS      PIC X(1).
                    88 W-DET-AJOUTER         VALUE 'A'.
                    88 W-DET-ANNULER         VALUE 'X'.
                 15 W-DET-OBJET     PIC X(16).
                 15 W-DET-DATE      PIC X(8).
              10 W-DET-VALEUR       PIC X(50).
      *    DETAIL EN COURS, 0 HORS DES DETAILS
       01  W-RANG                   PIC 9(9)  VALUE 0.
       01  W-DATE-MAXI              PIC X(8)  VALUE SPACES.
       01  W-PERIODE.
           05 W-PER-DEBUT           PIC X(8).
           05 W-PER-FIN             PIC X(8).
       01  W-RECHERCHE              PIC X(1).
           88 W-TROUVE                       VALUE 'O'.
           88 W-NON-TROUVE                   VALUE 'N'.
       01  W-JOUR-AVANT             PIC S9(9) COMP.
       01  W-JOURS-COUVERTS         PIC S9(9) COMP.
       01  W-CHIFFRES               PIC S9(4) COMP.
       01  W-JOURS-EXIGES           PIC 9(9).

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
       COPY CPSOCCTR.
       COPY CPSOCSEN.
       COPY CPSOCTYP.
       COPY CPSOCFET.
       COPY CPSOCDAT.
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
                 DISPLAY 'PGSOCACT - CONNEXION REFUSEE, CAUSE '
                         SCNX-MOTIF
              END-IF
           END-IF
           IF W-EN-ORDRE
              SET SPAS-DEBUTER TO TRUE
              MOVE 'PGSOCACT' TO SPAS-TRAIT
              MOVE W-VERSION  TO SPAS-VERSION
              CALL 'DASOCPAS' USING SPAS-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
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
              DISPLAY 'PGSOCACT - SOCCNX ABSENT OU SANS BASE'
           END-IF.

       2000-FAIRE-LE-PASSAGE.
           PERFORM 3000-LIRE-LE-FICHIER
           IF W-EN-ORDRE
              PERFORM 4000-RECEVOIR-L-ENVOI
           END-IF
           IF W-EN-ORDRE AND NOT W-DEJA-PRIS
              PERFORM 5000-TRAITER-L-ACTION
           END-IF
           IF W-EN-ORDRE
              PERFORM 7000-TERMINER
           END-IF.

      *----------------------------------------------------------------*
      * 2. LE FICHIER ENTIER EST LU ET CONTROLE AVANT TOUT TRAVAIL
      *----------------------------------------------------------------*
       3000-LIRE-LE-FICHIER.
           OPEN INPUT F-DEM
           IF FS-DEM-OK
              SET SCTR-COMMENCER TO TRUE
              MOVE 'DEMANDE' TO SCTR-CONTRAT
              MOVE 1         TO SCTR-MAJEURE
              MOVE 0         TO SCTR-MONTANT
              PERFORM 3900-CONTROLER-LE-CONTRAT
              PERFORM 3100-LIRE-UN-ENREGISTREMENT
              PERFORM UNTIL FS-DEM-FIN OR NOT W-EN-ORDRE
                 PERFORM 3200-PRENDRE-UN-ENREGISTREMENT
                 IF W-EN-ORDRE
                    PERFORM 3100-LIRE-UN-ENREGISTREMENT
                 END-IF
              END-PERFORM
              CLOSE F-DEM
              IF W-EN-ORDRE
                 SET SCTR-TERMINER TO TRUE
                 PERFORM 3900-CONTROLER-LE-CONTRAT
              END-IF
              IF W-EN-ORDRE
                 PERFORM 3300-CONTROLER-LA-COMPOSITION
              END-IF
           ELSE
              SET W-FICHIER-KO TO TRUE
              PERFORM 9800-REFUSER
           END-IF.

       3100-LIRE-UN-ENREGISTREMENT.
           READ F-DEM
           IF FS-DEM-OK
              ADD 1 TO W-LUS
           ELSE
              IF NOT FS-DEM-FIN
                 SET W-FICHIER-KO TO TRUE
                 PERFORM 9800-REFUSER
              END-IF
           END-IF.

       3200-PRENDRE-UN-ENREGISTREMENT.
           SET SCTR-LIRE TO TRUE
           MOVE SDEM-ENR TO SCTR-LIGNE
           PERFORM 3900-CONTROLER-LE-CONTRAT
           IF W-EN-ORDRE
              PERFORM 3210-CUMULER-L-EMPREINTE
           END-IF
           IF W-EN-ORDRE
              EVALUATE TRUE
                 WHEN SDEM-EN-TETE
                 WHEN SDEM-FIN
                    CONTINUE
                 WHEN SDEM-EST-ACTION AND W-NB-ACTIONS = 0
                    ADD 1 TO W-NB-ACTIONS
                    MOVE SDEM-CONTENU TO W-ACTION
                 WHEN SDEM-EST-DETAIL AND W-NB-ACTIONS = 1
                    PERFORM 3220-PRENDRE-UN-DETAIL
                 WHEN OTHER
                    SET W-ENREGISTREMENT-KO TO TRUE
                    PERFORM 9800-REFUSER
              END-EVALUATE
           END-IF.

       3210-CUMULER-L-EMPREINTE.
           SET SENV-CUMULER-EMPREINTE TO TRUE
           MOVE W-EMPREINTE TO SENV-EMPREINTE
           MOVE SDEM-ENR    TO SENV-LIGNE
           CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT
           MOVE SENV-EMPREINTE TO W-EMPREINTE.

       3220-PRENDRE-UN-DETAIL.
           IF W-NB-DETAILS < W-DETAILS-MAXI
              ADD 1 TO W-NB-DETAILS
              SET IX-DET TO W-NB-DETAILS
              MOVE SDEM-LIGNE TO W-DETAIL (IX-DET)
           ELSE
              SET W-NOMBRE-DE-DETAILS-KO TO TRUE
              PERFORM 9800-REFUSER
           END-IF.

      *    UNE ETAPE INCONNUE EST REFUSEE PLUS LOIN, PAR SPSOCSEN. UNE
      *    VALIDATION SANS REFERENCE AUSSI : DEMANDE INTROUVABLE.
       3300-CONTROLER-LA-COMPOSITION.
           EVALUATE TRUE
              WHEN W-NB-ACTIONS = 0
                 SET W-ACTION-ABSENTE TO TRUE
                 PERFORM 9800-REFUSER
              WHEN W-VALIDATION AND W-NB-DETAILS > 0
              WHEN NOT W-VALIDATION AND W-NB-DETAILS = 0
              WHEN W-OUVERTURE AND W-NB-DETAILS > 1
                 SET W-NOMBRE-DE-DETAILS-KO TO TRUE
                 PERFORM 9800-REFUSER
              WHEN NOT W-VALIDATION AND W-REFERENCE NOT = SPACES
                 SET W-REFERENCE-KO TO TRUE
                 PERFORM 9800-REFUSER
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

       3900-CONTROLER-LE-CONTRAT.
           CALL 'SPSOCCTR' USING SCTR-PARMS
           IF NOT SCTR-OK
              MOVE SCTR-RC TO W-MOTIF-RC
              PERFORM 9800-REFUSER
              MOVE SCTR-CODE TO W-CODE
           END-IF.

      *----------------------------------------------------------------*
      * 3. JOURNEE VERROUILLEE, PUIS NUMERO D'ENVOI (SOC-RG-17)
      *----------------------------------------------------------------*
       4000-RECEVOIR-L-ENVOI.
           SET SJOU-VERROUILLER TO TRUE
           CALL 'DASOCJOU' USING SJOU-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT
           IF SSQL-OK
              SET W-BANQUE-OUVERTE TO TRUE
              MOVE SJOU-DATE TO W-DATE-OUVERTE
           ELSE
              SET W-BANQUE-NEUVE TO TRUE
              MOVE W-PREMIERE-DATE TO W-DATE-OUVERTE
           END-IF
           IF W-EN-ORDRE
              SET SENV-LIRE-DERNIER TO TRUE
              PERFORM 4900-DESIGNER-L-ENVOI-RECU
              CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
              PERFORM 9010-ADMETTRE-ABSENT
           END-IF
           IF W-EN-ORDRE
              ADD 1 SENV-NUMERO GIVING W-ATTENDU
              EVALUATE TRUE
                 WHEN SCTR-NUMERO = W-ATTENDU
                    CONTINUE
                 WHEN SCTR-NUMERO > W-ATTENDU
                    SET W-ENVOI-MANQUANT TO TRUE
                    PERFORM 9800-REFUSER
                 WHEN OTHER
                    PERFORM 4100-COMPARER-L-ENVOI
              END-EVALUATE
           END-IF.

      *    DEJA PRIS ET IDENTIQUE : RIEN A FAIRE, SAUF REDIRE LA
      *    REFERENCE, QUE L'EMETTEUR N'A PEUT-ETRE PAS RECUE.
       4100-COMPARER-L-ENVOI.
           SET SENV-RELIRE TO TRUE
           PERFORM 4900-DESIGNER-L-ENVOI-RECU
           CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT
           IF W-EN-ORDRE
              IF SENV-EMPREINTE = W-EMPREINTE
                 SET W-DEJA-PRIS TO TRUE
                 IF W-DEMANDE
                    PERFORM 5110-CHERCHER-LA-DEMANDE
                    MOVE SACT-REF TO W-REFERENCE
                 END-IF
              ELSE
                 SET W-ENVOI-DIFFERENT TO TRUE
                 PERFORM 9800-REFUSER
              END-IF
           END-IF.

       4900-DESIGNER-L-ENVOI-RECU.
           MOVE 'DEMANDE'     TO SENV-CONTRAT
           MOVE SCTR-EMETTEUR TO SENV-EMETTEUR
           MOVE SCTR-NUMERO   TO SENV-NUMERO.

      *----------------------------------------------------------------*
      * 4 A 6. L'ACTION
      *----------------------------------------------------------------*
       5000-TRAITER-L-ACTION.
           IF W-VALIDATION
              PERFORM 5200-RECONNAITRE-LA-VALIDATION
              IF W-EN-ORDRE AND NOT W-DEJA-FAITE
                 PERFORM 5300-CHARGER-LA-DEMANDE
              END-IF
           ELSE
              PERFORM 5100-RECONNAITRE-LA-DEMANDE
           END-IF
           IF W-EN-ORDRE AND NOT W-DEJA-FAITE
              PERFORM 5400-CONTROLER-L-ACTION
              IF W-EN-ORDRE
                 IF W-VALIDATION
                    PERFORM 6500-VALIDER-ET-APPLIQUER
                 ELSE
                    PERFORM 6000-ENREGISTRER-LA-DEMANDE
                 END-IF
              END-IF
           END-IF.

      *    MEME AGENT, MEME CLE : LE CONTENU DOIT ETRE LE MEME, DETAIL
      *    PAR DETAIL ET DANS LE MEME ORDRE (SOC-RG-14).
       5100-RECONNAITRE-LA-DEMANDE.
           PERFORM 5110-CHERCHER-LA-DEMANDE
           IF W-EN-ORDRE AND SSQL-OK
              SET W-DEJA-FAITE TO TRUE
              MOVE SACT-REF TO W-REFERENCE
              IF SACT-TYPE NOT = W-GENRE
                 SET W-CLE-DEJA-PRISE TO TRUE
                 PERFORM 9800-REFUSER
              END-IF
              PERFORM VARYING W-RANG FROM 1 BY 1
                 UNTIL W-RANG > W-NB-DETAILS OR NOT W-EN-ORDRE
                 PERFORM 5120-COMPARER-UN-DETAIL
              END-PERFORM
              IF W-EN-ORDRE
                 MOVE W-NB-DETAILS TO SACT-LIGNE
                 PERFORM 5900-LIRE-LE-DETAIL-SUIVANT
                 IF SSQL-OK
                    SET W-CLE-DEJA-PRISE TO TRUE
                    PERFORM 9800-REFUSER
                 END-IF
              END-IF
           END-IF.

       5110-CHERCHER-LA-DEMANDE.
           SET SACT-CHERCHER-DEMANDE TO TRUE
           MOVE SPACES  TO SACT-REF
           MOVE W-AGENT TO SACT-AGENT
           MOVE W-CLE   TO SACT-CLE
           CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT.

       5120-COMPARER-UN-DETAIL.
           SUBTRACT 1 FROM W-RANG GIVING SACT-LIGNE
           PERFORM 5900-LIRE-LE-DETAIL-SUIVANT
           SET IX-DET TO W-RANG
           IF W-EN-ORDRE
              IF SSQL-AUCUNE-LIGNE
                 OR SACT-SENS   NOT = W-DET-SENS   (IX-DET)
                 OR SACT-OBJET  NOT = W-DET-OBJET  (IX-DET)
                 OR SACT-DATE   NOT = W-DET-DATE   (IX-DET)
                 OR SACT-VALEUR NOT = W-DET-VALEUR (IX-DET)
                 SET W-CLE-DEJA-PRISE TO TRUE
                 PERFORM 9800-REFUSER
              END-IF
           END-IF.

       5200-RECONNAITRE-LA-VALIDATION.
           SET SACT-CHERCHER-VALIDATION TO TRUE
           MOVE W-AGENT TO SACT-VALIDEUR
           MOVE W-CLE   TO SACT-CLE
           CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT
           IF W-EN-ORDRE AND SSQL-OK
              SET W-DEJA-FAITE TO TRUE
              IF SACT-REF = W-REFERENCE
                 PERFORM 5310-RELIRE-LA-DEMANDE
              ELSE
                 SET W-CLE-DEJA-PRISE TO TRUE
                 PERFORM 9800-REFUSER
              END-IF
              IF W-EN-ORDRE AND SACT-TYPE NOT = W-GENRE
                 SET W-CLE-DEJA-PRISE TO TRUE
                 PERFORM 9800-REFUSER
              END-IF
           END-IF.

       5300-CHARGER-LA-DEMANDE.
           PERFORM 5310-RELIRE-LA-DEMANDE
           EVALUATE TRUE
              WHEN NOT W-EN-ORDRE
                 CONTINUE
              WHEN SSQL-AUCUNE-LIGNE
              WHEN SACT-TYPE NOT = W-GENRE
                 SET W-REFERENCE-KO TO TRUE
                 PERFORM 9800-REFUSER
              WHEN SACT-VALIDEUR NOT = SPACES
                 SET W-DEJA-VALIDEE TO TRUE
                 PERFORM 9800-REFUSER
              WHEN OTHER
                 MOVE SACT-AGENT TO W-DEMANDEUR
                 MOVE 0 TO SACT-LIGNE
                 PERFORM 5900-LIRE-LE-DETAIL-SUIVANT
                 PERFORM UNTIL SSQL-AUCUNE-LIGNE OR NOT W-EN-ORDRE
                    PERFORM 5320-GARDER-LE-DETAIL
                 END-PERFORM
           END-EVALUATE.

       5310-RELIRE-LA-DEMANDE.
           SET SACT-RELIRE TO TRUE
           MOVE W-REFERENCE TO SACT-REF
           CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT.

       5320-GARDER-LE-DETAIL.
           IF W-NB-DETAILS < W-DETAILS-MAXI
              ADD 1 TO W-NB-DETAILS
              SET IX-DET TO W-NB-DETAILS
              MOVE SACT-SENS   TO W-DET-SENS   (IX-DET)
              MOVE SACT-OBJET  TO W-DET-OBJET  (IX-DET)
              MOVE SACT-DATE   TO W-DET-DATE   (IX-DET)
              MOVE SACT-VALEUR TO W-DET-VALEUR (IX-DET)
              PERFORM 5900-LIRE-LE-DETAIL-SUIVANT
           ELSE
              SET W-NOMBRE-DE-DETAILS-KO TO TRUE
              PERFORM 9800-REFUSER
           END-IF.

      *----------------------------------------------------------------*
      * REGLES DE L'ACTION, A LA DEMANDE PUIS A LA VALIDATION
      *----------------------------------------------------------------*
       5400-CONTROLER-L-ACTION.
           MOVE SPACES TO SSEN-ENTREE
           SET SSEN-CONTROLER-ACTION TO TRUE
           MOVE W-BANQUE       TO SSEN-BANQUE
           MOVE W-DATE-OUVERTE TO SSEN-DATE-OUVERTE
           MOVE W-ETAPE        TO SSEN-ETAPE
           MOVE W-GENRE        TO SSEN-TYPE
           MOVE W-AGENT        TO SSEN-AGENT
           MOVE W-CLE          TO SSEN-CLE
           MOVE W-DEMANDEUR    TO SSEN-DEMANDEUR
           PERFORM 5490-APPELER-SEN
           PERFORM VARYING W-RANG FROM 1 BY 1
              UNTIL W-RANG > W-NB-DETAILS OR NOT W-EN-ORDRE
              PERFORM 5410-CONTROLER-UN-DETAIL
           END-PERFORM
           IF W-EN-ORDRE
              MOVE 0 TO W-RANG
           END-IF.

       5410-CONTROLER-UN-DETAIL.
           SET IX-DET TO W-RANG
           SET SSEN-CONTROLER-DETAIL TO TRUE
           MOVE W-DET-SENS   (IX-DET) TO SSEN-SENS
           MOVE W-DET-OBJET  (IX-DET) TO SSEN-OBJET
           MOVE W-DET-DATE   (IX-DET) TO SSEN-DATE
           MOVE W-DET-VALEUR (IX-DET) TO SSEN-VALEUR
           IF W-OUVERTURE
              PERFORM 5420-LIRE-LE-JOUR
           END-IF
           IF W-EN-ORDRE
              PERFORM 5490-APPELER-SEN
           END-IF
           IF W-EN-ORDRE
              PERFORM 5430-CHERCHER-UN-DOUBLE
           END-IF
           IF W-EN-ORDRE
              EVALUATE TRUE
                 WHEN W-CALENDRIER
                    PERFORM 5500-COMPARER-AVEC-T2
                 WHEN W-PARAMETRE
                    PERFORM 5600-CONTROLER-LE-PARAMETRE
                 WHEN W-TRAITEMENT
                    PERFORM 5700-CONTROLER-LA-PERIODE
                 WHEN OTHER
                    PERFORM 5800-CONTROLER-L-OUVERTURE
              END-EVALUATE
           END-IF.

      *    UNE DATE FAUSSE N'EST PAS CHERCHEE : SPSOCSEN LA REFUSE.
       5420-LIRE-LE-JOUR.
           MOVE W-DET-DATE (IX-DET) TO SDAT-DATE
           CALL 'SPSOCDAT' USING SDAT-PARMS
           IF SDAT-OK
              SET SCAL-LIRE TO TRUE
              MOVE SDAT-DATE TO SCAL-DATE
              PERFORM 9200-APPELER-CAL
              MOVE SCAL-OUVRE TO SSEN-OUVRABLE
           END-IF.

      *    DEUX FOIS LE MEME OBJET, LE MEME JOUR, DANS LE MEME SENS. UNE
      *    DATE PLUS GRANDE QUE TOUTES LES AUTRES N'EST PAS CHERCHEE.
       5430-CHERCHER-UN-DOUBLE.
           IF W-DET-DATE (IX-DET) > W-DATE-MAXI
              MOVE W-DET-DATE (IX-DET) TO W-DATE-MAXI
           ELSE
              PERFORM VARYING IX-AVANT FROM 1 BY 1
                 UNTIL IX-AVANT = IX-DET OR NOT W-EN-ORDRE
                 IF W-DET-CLE (IX-AVANT) = W-DET-CLE (IX-DET)
                    SET W-DETAIL-EN-DOUBLE TO TRUE
                    PERFORM 9800-REFUSER
                 END-IF
              END-PERFORM
           END-IF.

       5490-APPELER-SEN.
           CALL 'SPSOCSEN' USING SSEN-PARMS
           IF NOT SSEN-OK
              MOVE SSEN-RC TO W-MOTIF-RC
              PERFORM 9800-REFUSER
           END-IF.

      *    UNE FERMETURE EXCEPTIONNELLE EST ADMISE, MAIS SIGNALEE A
      *    CELUI QUI VALIDERA (SOC-RG-07).
       5500-COMPARER-AVEC-T2.
           MOVE W-DET-DATE (IX-DET) TO SFET-DATE
           CALL 'SPSOCFET' USING SFET-PARMS
           IF SFET-REPONSE NOT = W-DET-VALEUR (IX-DET) (1:1)
              SET W-CODE-ALERTE TO TRUE
              DISPLAY 'PGSOCACT - ECART AVEC LES JOURS DE T2 : '
                      SFET-DATE ', DEMANDE ' W-DET-VALEUR (IX-DET) (1:1)
                      ', T2 ' SFET-REPONSE
           END-IF.

       5600-CONTROLER-LE-PARAMETRE.
           MOVE W-DET-OBJET  (IX-DET) TO SPAR-CODE
           MOVE W-DET-DATE   (IX-DET) TO SPAR-DATE
           MOVE W-DET-VALEUR (IX-DET) TO SPAR-VALEUR
           SET SPAR-LIRE-DEFINITION TO TRUE
           PERFORM 9300-APPELER-PAR
           IF W-EN-ORDRE AND SSQL-AUCUNE-LIGNE
              SET W-PARAMETRE-INCONNU TO TRUE
              PERFORM 9800-REFUSER
           END-IF
           IF W-EN-ORDRE AND W-DET-AJOUTER (IX-DET)
              PERFORM 5610-CONTROLER-LA-VALEUR
           END-IF
           IF W-EN-ORDRE
              PERFORM 5620-CHERCHER-LA-VALEUR
           END-IF.

       5610-CONTROLER-LA-VALEUR.
           MOVE SPAR-TYPE   TO STYP-TYPE
           MOVE SPAR-MINI   TO STYP-MINI
           MOVE SPAR-MAXI   TO STYP-MAXI
           MOVE SPAR-VALEUR TO STYP-VALEUR
           MOVE SPACE       TO STYP-PRESENCE
           IF STYP-TEXTE
              SET SPAR-CHERCHER-TEXTE TO TRUE
              PERFORM 9300-APPELER-PAR
              IF SSQL-OK
                 SET STYP-DANS-LA-LISTE TO TRUE
              END-IF
           END-IF
           IF W-EN-ORDRE
              CALL 'SPSOCTYP' USING STYP-PARMS
              IF NOT STYP-OK
                 MOVE STYP-RC TO W-MOTIF-RC
                 PERFORM 9800-REFUSER
              END-IF
           END-IF.

      *    LA VALEUR DE CE JOUR EXISTE SI ELLE EST EN VIGUEUR DEPUIS CE
      *    JOUR MEME. UN DETAIL PRECEDENT A PU L'ANNULER.
       5620-CHERCHER-LA-VALEUR.
           SET SPAR-LIRE-EN-VIGUEUR TO TRUE
           PERFORM 9300-APPELER-PAR
           SET W-NON-TROUVE TO TRUE
           IF SSQL-OK AND SPAR-EFFET = W-DET-DATE (IX-DET)
              SET W-TROUVE TO TRUE
           END-IF
           IF W-EN-ORDRE AND W-TROUVE AND W-DET-AJOUTER (IX-DET)
              PERFORM VARYING IX-AVANT FROM 1 BY 1
                 UNTIL IX-AVANT = IX-DET OR W-NON-TROUVE
                 IF W-DET-ANNULER (IX-AVANT)
                    AND W-DET-OBJET (IX-AVANT) = W-DET-OBJET (IX-DET)
                    AND W-DET-DATE  (IX-AVANT) = W-DET-DATE  (IX-DET)
                    SET W-NON-TROUVE TO TRUE
                 END-IF
              END-PERFORM
           END-IF
           EVALUATE TRUE
              WHEN NOT W-EN-ORDRE
                 CONTINUE
              WHEN W-DET-AJOUTER (IX-DET) AND W-TROUVE
                 SET W-VALEUR-DEJA-LA TO TRUE
                 PERFORM 9800-REFUSER
              WHEN W-DET-ANNULER (IX-DET) AND W-NON-TROUVE
                 SET W-VALEUR-ABSENTE TO TRUE
                 PERFORM 9800-REFUSER
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

      *    LES PERIODES D'UN TRAITEMENT SE SUIVENT SANS SE RECOUVRIR :
      *    SEULE LA DERNIERE COMPTE, AVEC CE QUE LES DETAILS PRECEDENTS
      *    EN FERONT (SOC-RG-05).
       5700-CONTROLER-LA-PERIODE.
           MOVE W-DET-OBJET (IX-DET) TO SATT-TRAIT
           SET SATT-LIRE-DERNIERE TO TRUE
           CALL 'DASOCATT' USING SATT-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT
           MOVE SATT-DEBUT TO W-PER-DEBUT
           MOVE SATT-FIN   TO W-PER-FIN
           PERFORM VARYING IX-AVANT FROM 1 BY 1
              UNTIL IX-AVANT = IX-DET
              IF W-DET-OBJET (IX-AVANT) = W-DET-OBJET (IX-DET)
                 IF W-DET-AJOUTER (IX-AVANT)
                    MOVE W-DET-DATE (IX-AVANT) TO W-PER-DEBUT
                    MOVE SPACES                TO W-PER-FIN
                 ELSE
                    MOVE W-DET-DATE (IX-AVANT) TO W-PER-FIN
                 END-IF
              END-IF
           END-PERFORM
           IF W-EN-ORDRE
              PERFORM 5710-JUGER-LA-PERIODE
           END-IF.

      *    AJOUTER : APRES LA FIN DE LA PERIODE PRECEDENTE.
      *    METTRE FIN : PAS AVANT LE DEBUT, ET PAS SI C'EST DEJA FINI.
       5710-JUGER-LA-PERIODE.
           EVALUATE TRUE
              WHEN W-DET-AJOUTER (IX-DET) AND W-PER-DEBUT = SPACES
                 CONTINUE
              WHEN W-DET-AJOUTER (IX-DET) AND W-PER-FIN NOT = SPACES
                 AND W-DET-DATE (IX-DET) > W-PER-FIN
                 CONTINUE
              WHEN W-DET-ANNULER (IX-DET) AND W-PER-DEBUT NOT = SPACES
                 AND W-DET-DATE (IX-DET) NOT < W-PER-DEBUT
                 AND (W-PER-FIN = SPACES
                      OR W-PER-FIN NOT < W-DATE-OUVERTE)
                 CONTINUE
              WHEN OTHER
                 SET W-PERIODE-KO TO TRUE
                 PERFORM 9800-REFUSER
           END-EVALUATE.

      *    LE CONTRAT JOURNEE PORTE LE JOUR OUVRABLE PRECEDENT ET LE
      *    SUIVANT : TOUS DEUX DOIVENT ETRE CONNUS.
       5800-CONTROLER-L-OUVERTURE.
           MOVE W-DET-DATE (IX-DET) TO SCAL-DATE
           SET SCAL-OUVRABLE-PRECEDENT TO TRUE
           PERFORM 9200-APPELER-CAL
           IF W-EN-ORDRE AND SSQL-AUCUNE-LIGNE
              SET W-SANS-JOUR-PRECEDENT TO TRUE
              PERFORM 9800-REFUSER
           END-IF
           IF W-EN-ORDRE
              SET SCAL-OUVRABLE-SUIVANT TO TRUE
              PERFORM 9200-APPELER-CAL
           END-IF
           IF W-EN-ORDRE AND SSQL-AUCUNE-LIGNE
              SET W-SANS-JOUR-SUIVANT TO TRUE
              PERFORM 9800-REFUSER
           END-IF
           IF W-EN-ORDRE
              PERFORM 5810-MESURER-LE-CALENDRIER
           END-IF.

      *    SOC-RG-08 : TROP COURT, LA JOURNEE S'OUVRE AVEC UNE ALERTE.
       5810-MESURER-LE-CALENDRIER.
           SET SPAR-LIRE-EN-VIGUEUR TO TRUE
           MOVE W-JOURS-MINI        TO SPAR-CODE
           MOVE W-DET-DATE (IX-DET) TO SPAR-DATE
           PERFORM 9300-APPELER-PAR
           IF W-EN-ORDRE AND SSQL-AUCUNE-LIGNE
              SET W-VALEUR-ABSENTE TO TRUE
              PERFORM 9800-REFUSER
           END-IF
           IF W-EN-ORDRE
      *       VALEUR CONTROLEE PAR SPSOCTYP : RIEN QUE DES CHIFFRES.
              MOVE 0 TO W-CHIFFRES
              INSPECT SPAR-VALEUR TALLYING W-CHIFFRES
                 FOR CHARACTERS BEFORE INITIAL SPACE
              MOVE SPAR-VALEUR (1:W-CHIFFRES) TO W-JOURS-EXIGES
              MOVE W-DET-DATE (IX-DET) TO SDAT-DATE
              CALL 'SPSOCDAT' USING SDAT-PARMS
              MOVE SDAT-JOUR TO W-JOUR-AVANT
              SET SCAL-DERNIER-CONNU TO TRUE
              PERFORM 9200-APPELER-CAL
           END-IF
           IF W-EN-ORDRE
              MOVE SCAL-TROUVEE TO SDAT-DATE
              CALL 'SPSOCDAT' USING SDAT-PARMS
              SUBTRACT W-JOUR-AVANT FROM SDAT-JOUR
                 GIVING W-JOURS-COUVERTS
              IF W-JOURS-COUVERTS < W-JOURS-EXIGES
                 SET W-CODE-ALERTE TO TRUE
                 DISPLAY 'PGSOCACT - CALENDRIER COURT : DERNIER JOUR '
                         SCAL-TROUVEE
              END-IF
           END-IF.

       5900-LIRE-LE-DETAIL-SUIVANT.
           SET SACT-DETAIL-SUIVANT TO TRUE
           CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT.

      *----------------------------------------------------------------*
      * DEMANDE : ENREGISTREE, RIEN NE CHANGE (SOC-RG-18)
      *----------------------------------------------------------------*
       6000-ENREGISTRER-LA-DEMANDE.
           IF W-CALENDRIER
              PERFORM 6100-ESSAYER-LE-CALENDRIER
           END-IF
           IF W-EN-ORDRE
              MOVE 'SOC'          TO SREF-PERIMETRE
              MOVE W-DATE-OUVERTE TO SREF-DATE
              CALL 'DASOCREF' USING SREF-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
           END-IF
           IF W-EN-ORDRE
              MOVE SREF-REFERENCE TO W-REFERENCE
              SET SACT-DEMANDER TO TRUE
              MOVE W-REFERENCE TO SACT-REF
              MOVE W-GENRE     TO SACT-TYPE
              MOVE W-AGENT     TO SACT-AGENT
              MOVE W-CLE       TO SACT-CLE
              MOVE SPAS-NUMERO TO SACT-PASSAGE
              CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
              ADD 1 TO W-ECRITS
           END-IF
           PERFORM VARYING W-RANG FROM 1 BY 1
              UNTIL W-RANG > W-NB-DETAILS OR NOT W-EN-ORDRE
              PERFORM 6200-ENREGISTRER-UN-DETAIL
           END-PERFORM.

      *    UN TROU EST VU DES LA DEMANDE : LA MODIFICATION EST FAITE,
      *    CONTROLEE, PUIS DEFAITE.
       6100-ESSAYER-LE-CALENDRIER.
           SET SCNX-POSER-REPERE TO TRUE
           PERFORM 9100-APPELER-CNX
           PERFORM VARYING W-RANG FROM 1 BY 1
              UNTIL W-RANG > W-NB-DETAILS OR NOT W-EN-ORDRE
              SET IX-DET TO W-RANG
              PERFORM 6610-POSER-LE-JOUR
           END-PERFORM
           IF W-EN-ORDRE
              PERFORM 6700-PARCOURIR-LE-CALENDRIER
           END-IF
           IF W-EN-ORDRE
              SET SCNX-REVENIR-AU-REPERE TO TRUE
              PERFORM 9100-APPELER-CNX
           END-IF.

       6200-ENREGISTRER-UN-DETAIL.
           SET IX-DET TO W-RANG
           SET SACT-AJOUTER-DETAIL TO TRUE
           MOVE W-RANG                TO SACT-LIGNE
           MOVE W-DET-SENS   (IX-DET) TO SACT-SENS
           MOVE W-DET-OBJET  (IX-DET) TO SACT-OBJET
           MOVE W-DET-DATE   (IX-DET) TO SACT-DATE
           MOVE W-DET-VALEUR (IX-DET) TO SACT-VALEUR
           CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT
           ADD 1 TO W-ECRITS.

      *----------------------------------------------------------------*
      * VALIDATION : ENREGISTREE, PUIS L'ACTION EST APPLIQUEE
      *----------------------------------------------------------------*
       6500-VALIDER-ET-APPLIQUER.
           EVALUATE TRUE
              WHEN W-CALENDRIER
                 MOVE 'CALENDRIER'   TO SENV-CONTRAT
                 MOVE W-DATE-OUVERTE TO SENV-DATE
                 PERFORM 6800-RESERVER-UN-ENVOI
                 PERFORM 6750-LIRE-LE-JOUR-OUVRABLE
                 MOVE SCAL-TROUVEE TO W-SUIVANT-AVANT
              WHEN W-OUVERTURE
                 MOVE 'JOURNEE'      TO SENV-CONTRAT
                 MOVE W-DET-DATE (1) TO SENV-DATE
                 PERFORM 6800-RESERVER-UN-ENVOI
              WHEN OTHER
                 CONTINUE
           END-EVALUATE
           IF W-EN-ORDRE
              SET SACT-VALIDER TO TRUE
              MOVE W-REFERENCE TO SACT-REF
              MOVE W-DEMANDEUR TO SACT-AGENT
              MOVE W-AGENT     TO SACT-VALIDEUR
              MOVE W-CLE       TO SACT-CLE
              MOVE SPAS-NUMERO TO SACT-PASSAGE
              CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
              ADD 1 TO W-ECRITS
           END-IF
           PERFORM VARYING W-RANG FROM 1 BY 1
              UNTIL W-RANG > W-NB-DETAILS OR NOT W-EN-ORDRE
              PERFORM 6600-APPLIQUER-UN-DETAIL
           END-PERFORM
           IF W-EN-ORDRE AND W-CALENDRIER
              PERFORM 6700-PARCOURIR-LE-CALENDRIER
              IF W-EN-ORDRE AND W-BANQUE-OUVERTE
                 PERFORM 6740-REDIRE-LA-JOURNEE
              END-IF
           END-IF.

       6600-APPLIQUER-UN-DETAIL.
           SET IX-DET TO W-RANG
           EVALUATE TRUE
              WHEN W-CALENDRIER
                 PERFORM 6610-POSER-LE-JOUR
              WHEN W-PARAMETRE
                 PERFORM 6620-CHANGER-LE-PARAMETRE
              WHEN W-TRAITEMENT
                 PERFORM 6630-CHANGER-LE-TRAITEMENT
              WHEN OTHER
                 PERFORM 6640-OUVRIR-LA-JOURNEE
           END-EVALUATE
           ADD 1 TO W-ECRITS.

       6610-POSER-LE-JOUR.
           SET SCAL-POSER TO TRUE
           MOVE W-DET-DATE   (IX-DET) TO SCAL-DATE
           MOVE W-DET-VALEUR (IX-DET) TO SCAL-OUVRE
           CALL 'DASOCCAL' USING SCAL-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT.

       6620-CHANGER-LE-PARAMETRE.
           IF W-DET-AJOUTER (IX-DET)
              SET SPAR-AJOUTER TO TRUE
           ELSE
              SET SPAR-ANNULER TO TRUE
           END-IF
           MOVE W-DET-OBJET  (IX-DET) TO SPAR-CODE
           MOVE W-DET-DATE   (IX-DET) TO SPAR-DATE
           MOVE W-DET-VALEUR (IX-DET) TO SPAR-VALEUR
           MOVE W-REFERENCE           TO SPAR-ACTION
           CALL 'DASOCPAR' USING SPAR-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT.

       6630-CHANGER-LE-TRAITEMENT.
           MOVE W-DET-OBJET (IX-DET) TO SATT-TRAIT
           IF W-DET-AJOUTER (IX-DET)
              SET SATT-AJOUTER TO TRUE
              MOVE W-DET-DATE (IX-DET) TO SATT-DEBUT
              MOVE W-REFERENCE         TO SATT-ACTION
           ELSE
              SET SATT-LIRE-DERNIERE TO TRUE
              CALL 'DASOCATT' USING SATT-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
              SET SATT-METTRE-FIN TO TRUE
              MOVE W-DET-DATE (IX-DET) TO SATT-FIN
           END-IF
           IF W-EN-ORDRE
              CALL 'DASOCATT' USING SATT-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
           END-IF.

       6640-OUVRIR-LA-JOURNEE.
           SET SJOU-OUVRIR TO TRUE
           MOVE W-DET-DATE (IX-DET) TO SJOU-DATE
           MOVE SPAS-NUMERO         TO SJOU-PASSAGE
           CALL 'DASOCJOU' USING SJOU-PARMS SSQL-RESULTAT
           PERFORM 9000-EXIGER-FAIT.

      *    DU PREMIER JOUR CONNU AU DERNIER, CHAQUE JOUR SUIT LE
      *    PRECEDENT (SOC-RG-07).
       6700-PARCOURIR-LE-CALENDRIER.
           MOVE 0 TO W-JOUR-AVANT
           MOVE W-PREMIERE-DATE TO SCAL-DATE
           PERFORM 6710-LIRE-LE-JOUR-SUIVANT
           PERFORM UNTIL SSQL-AUCUNE-LIGNE OR NOT W-EN-ORDRE
              MOVE SCAL-TROUVEE TO SDAT-DATE
              CALL 'SPSOCDAT' USING SDAT-PARMS
              IF W-JOUR-AVANT > 0
                 SUBTRACT 1 FROM SDAT-JOUR GIVING W-JOURS-COUVERTS
                 IF W-JOURS-COUVERTS NOT = W-JOUR-AVANT
                    SET W-CALENDRIER-TROUE TO TRUE
                    MOVE 0 TO W-RANG
                    PERFORM 9800-REFUSER
                    DISPLAY 'PGSOCACT - IL MANQUE DES JOURS ENTRE '
                            SCAL-DATE ' ET ' SCAL-TROUVEE
                 END-IF
              END-IF
              IF W-EN-ORDRE
                 MOVE SDAT-JOUR    TO W-JOUR-AVANT
                 MOVE SCAL-TROUVEE TO SCAL-DATE
                 PERFORM 6710-LIRE-LE-JOUR-SUIVANT
              END-IF
           END-PERFORM.

       6710-LIRE-LE-JOUR-SUIVANT.
           SET SCAL-CONNU-SUIVANT TO TRUE
           PERFORM 9200-APPELER-CAL.

      *    LE CONTRAT JOURNEE PORTE LE JOUR OUVRABLE SUIVANT. S'IL
      *    CHANGE, UN NOUVEL ENVOI LE DIT : UN MEME NUMERO GARDE
      *    TOUJOURS LE MEME CONTENU (SOC-RG-17).
       6740-REDIRE-LA-JOURNEE.
           PERFORM 6750-LIRE-LE-JOUR-OUVRABLE
           IF W-EN-ORDRE AND SCAL-TROUVEE NOT = W-SUIVANT-AVANT
              MOVE 'JOURNEE'      TO SENV-CONTRAT
              MOVE W-DATE-OUVERTE TO SENV-DATE
              PERFORM 6800-RESERVER-UN-ENVOI
           END-IF.

       6750-LIRE-LE-JOUR-OUVRABLE.
           IF W-EN-ORDRE
              SET SCAL-OUVRABLE-SUIVANT TO TRUE
              MOVE W-DATE-OUVERTE TO SCAL-DATE
              PERFORM 9200-APPELER-CAL
           END-IF.

      *    LE PRECEDENT ENVOI DU MEME CONTRAT DOIT ETRE ECRIT (C-13).
      *    SENV-CONTRAT ET SENV-DATE SONT DEJA CHOISIS.
       6800-RESERVER-UN-ENVOI.
           MOVE 'SOC'     TO SENV-EMETTEUR
           MOVE SENV-DATE TO W-PER-DEBUT
           SET SENV-LIRE-DERNIER TO TRUE
           CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT
           IF W-EN-ORDRE AND SSQL-OK AND NOT SENV-EST-ECRIT
              SET W-ENVOI-NON-ECRIT TO TRUE
              PERFORM 9800-REFUSER
           END-IF
           IF W-EN-ORDRE
              ADD 1 TO SENV-NUMERO
                 ON SIZE ERROR
                    SET W-ENVOIS-EPUISES TO TRUE
                    PERFORM 9800-REFUSER
              END-ADD
           END-IF
           IF W-EN-ORDRE
              SET SENV-ENREGISTRER TO TRUE
              MOVE W-PER-DEBUT TO SENV-DATE
              MOVE SPACES      TO SENV-EMPREINTE
              MOVE SPAS-NUMERO TO SENV-PASSAGE
              CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
           END-IF.

      *----------------------------------------------------------------*
      * 7. ENVOI RECU, FIN DU PASSAGE, VALIDATION DE TOUT
      *----------------------------------------------------------------*
       7000-TERMINER.
           IF NOT W-DEJA-PRIS
              SET SENV-ENREGISTRER TO TRUE
              PERFORM 4900-DESIGNER-L-ENVOI-RECU
              MOVE SCTR-DATE   TO SENV-DATE
              MOVE W-EMPREINTE TO SENV-EMPREINTE
              MOVE SPAS-NUMERO TO SENV-PASSAGE
              CALL 'DASOCENV' USING SENV-PARMS SSQL-RESULTAT
              PERFORM 9000-EXIGER-FAIT
           END-IF
           IF W-EN-ORDRE
              PERFORM 8100-ECRIRE-LA-FIN
           END-IF
           IF W-EN-ORDRE
              SET SCNX-VALIDER TO TRUE
              PERFORM 9100-APPELER-CNX
           END-IF
           IF W-EN-ORDRE
              IF W-DEJA-PRIS OR W-DEJA-FAITE
                 DISPLAY 'PGSOCACT - DEJA FAIT, RIEN N''A CHANGE'
              END-IF
              DISPLAY 'PGSOCACT - CODE ' W-CODE ', REFERENCE '
                      W-REFERENCE
           END-IF.

      *----------------------------------------------------------------*
      * 8. REFUS OU ERREUR : RIEN NE RESTE, SAUF LA TRACE
      *----------------------------------------------------------------*
       8000-ANNULER.
           MOVE 0 TO W-ECRITS
           SET SCNX-ANNULER TO TRUE
           CALL 'DASOCCNX' USING SCNX-PARMS SSQL-RESULTAT
           IF SSQL-OK AND W-REFUSE
              SET SACT-REFUSER TO TRUE
              MOVE SPAS-NUMERO TO SACT-PASSAGE
              MOVE W-AGENT     TO SACT-AGENT
              MOVE W-CLE       TO SACT-CLE
              MOVE W-MOTIF-RC  TO SACT-MOTIF
              CALL 'DASOCACT' USING SACT-PARMS SSQL-RESULTAT
           END-IF
           IF SSQL-OK
              PERFORM 8100-ECRIRE-LA-FIN
           END-IF
           IF SSQL-OK
              SET SCNX-VALIDER TO TRUE
              CALL 'DASOCCNX' USING SCNX-PARMS SSQL-RESULTAT
           END-IF
           IF NOT SSQL-OK
              PERFORM 9900-SIGNALER-L-ERREUR
              DISPLAY 'PGSOCACT - PASSAGE ' SPAS-NUMERO ' SANS FIN'
           END-IF.

       8100-ECRIRE-LA-FIN.
           SET SPAS-FINIR TO TRUE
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
              DISPLAY 'PGSOCACT - DECONNEXION MANQUEE, SQLCODE '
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

       9300-APPELER-PAR.
           CALL 'DASOCPAR' USING SPAR-PARMS SSQL-RESULTAT
           PERFORM 9010-ADMETTRE-ABSENT.

       9800-REFUSER.
           SET W-REFUSE TO TRUE
           SET W-CODE-ERREUR TO TRUE
           DISPLAY 'PGSOCACT - REFUS, MOTIF ' W-MOTIF-RC
                   ', DETAIL ' W-RANG.

       9900-SIGNALER-L-ERREUR.
           SET W-EN-ERREUR TO TRUE
           SET W-CODE-ERREUR TO TRUE
           DISPLAY 'PGSOCACT - ERREUR DE LA BASE, SQLCODE ' SSQL-CODE
                   ', SQLSTATE ' SSQL-ETAT.
