      *----------------------------------------------------------------*
      * CPSOCSEN - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPSOCSEN
      * SOCLE - ACTION SENSIBLE PERMISE OU NON
      * (SOC-RG-01, 02, 05, 09, 11 ET 18)
      *----------------------------------------------------------------*
       01  SSEN-PARMS.
           05 SSEN-ENTREE.
              10 SSEN-FONCTION      PIC X(1).
                 88 SSEN-CONTROLER-ACTION   VALUE 'A'.
                 88 SSEN-CONTROLER-DETAIL   VALUE 'D'.
      *       LA BANQUE : UNE JOURNEE EST-ELLE OUVERTE, ET LAQUELLE ?
              10 SSEN-BANQUE        PIC X(1).
                 88 SSEN-BANQUE-OUVERTE     VALUE 'O'.
                 88 SSEN-BANQUE-NEUVE       VALUE 'N'.
              10 SSEN-DATE-OUVERTE  PIC X(8).
      *       L'ACTION
              10 SSEN-ETAPE         PIC X(1).
                 88 SSEN-DEMANDE            VALUE 'D'.
                 88 SSEN-VALIDATION         VALUE 'V'.
              10 SSEN-TYPE          PIC X(3).
                 88 SSEN-CALENDRIER         VALUE 'CAL'.
                 88 SSEN-PARAMETRE          VALUE 'PAR'.
                 88 SSEN-TRAITEMENT         VALUE 'ATT'.
                 88 SSEN-OUVERTURE          VALUE 'OUV'.
              10 SSEN-AGENT         PIC X(6).
              10 SSEN-CLE           PIC X(35).
      *       VALIDATION : L'AGENT QUI AVAIT FAIT LA DEMANDE
              10 SSEN-DEMANDEUR     PIC X(6).
      *       UN DETAIL
              10 SSEN-SENS          PIC X(1).
                 88 SSEN-AJOUTER            VALUE 'A'.
                 88 SSEN-ANNULER            VALUE 'X'.
              10 SSEN-OBJET         PIC X(16).
              10 SSEN-DATE          PIC X(8).
              10 SSEN-VALEUR        PIC X(50).
                 88 SSEN-JOUR-O-OU-N        VALUES 'O' 'N'.
      *       OUVERTURE : LE JOUR EST-IL OUVRABLE AU CALENDRIER ?
              10 SSEN-OUVRABLE      PIC X(1).
                 88 SSEN-JOUR-OUVRABLE      VALUE 'O'.
           05 SSEN-RC               PIC 9(2).
              88 SSEN-OK                    VALUE 00.
              88 SSEN-APPEL-KO              VALUE 41.
              88 SSEN-ETAPE-KO              VALUE 42.
              88 SSEN-TYPE-KO               VALUE 43.
              88 SSEN-AGENT-KO              VALUE 44.
              88 SSEN-CLE-KO                VALUE 45.
              88 SSEN-MEME-PERSONNE         VALUE 46.
              88 SSEN-SENS-KO               VALUE 47.
              88 SSEN-OBJET-KO              VALUE 48.
              88 SSEN-DATE-KO               VALUE 49.
              88 SSEN-DATE-TROP-TOT         VALUE 50.
              88 SSEN-VALEUR-KO             VALUE 55.
              88 SSEN-DEJA-OUVERTE          VALUE 56.
              88 SSEN-JOUR-NON-OUVRABLE     VALUE 57.
              88 SSEN-ATTENTE-SANS-FIN      VALUE 58.
