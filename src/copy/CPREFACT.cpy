      *----------------------------------------------------------------*
      * CPREFACT - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFACT
      * REFERENTIEL - AGENT, CLE, REFERENCE ET DEUX PERSONNES
      * (REF-RG-20, 30 ET 31)
      *----------------------------------------------------------------*
       01  RACT-PARMS.
           05 RACT-ENTREE.
              10 RACT-FONCTION      PIC X(1).
                 88 RACT-LIGNE             VALUE 'L'.
                 88 RACT-CLE-CONNUE        VALUE 'C'.
                 88 RACT-VALIDER           VALUE 'V'.
                 88 RACT-LEVER             VALUE 'B'.
      *       LA LIGNE DU FICHIER REFDEMANDE
              10 RACT-SENS          PIC X(1).
                 88 RACT-DEMANDE           VALUE 'D'.
                 88 RACT-VALIDATION        VALUE 'V'.
              10 RACT-TYPE          PIC X(3).
                 88 RACT-IMMEDIAT          VALUES 'BLO' 'DCD' 'RMA'.
              10 RACT-AGENT         PIC X(6).
              10 RACT-CLE           PIC X(35).
              10 RACT-REFERENCE     PIC X(21).
      *       FONCTION C : LA CLE A DEJA SERVI A CET AGENT
              10 RACT-CONTENU       PIC X(1).
                 88 RACT-MEME-CONTENU      VALUE 'O'.
                 88 RACT-AUTRE-CONTENU     VALUE 'N'.
      *       FONCTION V : LA DEMANDE QUE LA REFERENCE DESIGNE
              10 RACT-RECHERCHE     PIC X(1).
                 88 RACT-RECEVABLE         VALUE 'O'.
                 88 RACT-INCONNUE-OU-REJETEE VALUE 'N'.
              10 RACT-TYPE-DEMANDE  PIC X(3).
              10 RACT-DEMANDEUR     PIC X(6).
              10 RACT-APPLICATION   PIC X(1).
                 88 RACT-DEJA-APPLIQUEE    VALUE 'O'.
                 88 RACT-PAS-APPLIQUEE     VALUE 'N'.
      *       FONCTION B : LE BLOCAGE CITE
              10 RACT-BLOCAGE       PIC X(1).
                 88 RACT-BLOCAGE-ACTIF     VALUE 'A'.
                 88 RACT-BLOCAGE-LEVE      VALUE 'L'.
                 88 RACT-BLOCAGE-INCONNU   VALUE 'I'.
      *    FONCTION L : A ESPACES SI LA LIGNE EST REFUSEE
           05 RACT-EFFET            PIC X(1).
              88 RACT-TOUT-DE-SUITE        VALUE 'I'.
              88 RACT-APRES-VALIDATION     VALUE 'A'.
              88 RACT-VALIDATION-LUE       VALUE 'V'.
           05 RACT-RC               PIC 9(4).
              88 RACT-OK                   VALUE 0000.
              88 RACT-APPEL-KO             VALUE 0032.
              88 RACT-BLOCAGE-KO           VALUE 2001.
              88 RACT-MEME-PERSONNE        VALUE 3001.
              88 RACT-REFERENCE-KO         VALUE 3002.
              88 RACT-DEJA-VALIDEE         VALUE 3003.
              88 RACT-SANS-VALIDATION      VALUE 3006.
              88 RACT-CLE-REPRISE          VALUE 3101.
              88 RACT-AGENT-OU-CLE-KO      VALUE 3102.
              88 RACT-SENS-KO              VALUE 3103.
              88 RACT-REFERENCE-EN-TROP    VALUE 3104.
