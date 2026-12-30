      *----------------------------------------------------------------*
      * CPREFOUV - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFOUV
      * REFERENTIEL - OUVERTURE, REPRESENTANTS ET BENEFICIAIRES
      * (REF-RG-06, 07, 13 ET 14)
      *----------------------------------------------------------------*
       01  ROUV-PARMS.
           05 ROUV-ENTREE.
              10 ROUV-FONCTION      PIC X(1).
                 88 ROUV-OUVRIR            VALUE 'O'.
                 88 ROUV-UN-REPRESENTANT   VALUE 'R'.
                 88 ROUV-UN-BENEFICIAIRE   VALUE 'B'.
      *       LA JOURNEE OUVERTE
              10 ROUV-DATE          PIC X(8).
      *       FONCTION O
              10 ROUV-FORME         PIC X(100).
                 88 ROUV-INDIVIDUEL        VALUE 'I'.
                 88 ROUV-JOINT             VALUE 'J'.
              10 ROUV-CONVENTION    PIC X(100).
      *       LE PARAMETRE CPT-TITUL-MAXI
              10 ROUV-MAXI          PIC 9(2).
                 88 ROUV-MAXI-ADMIS        VALUES 2 THRU 10.
      *       LE NOMBRE DEMANDE, MEME AU-DELA DE LA TABLE
              10 ROUV-NOMBRE        PIC 9(3).
              10 ROUV-TITULAIRE     OCCURS 10 TIMES.
                 15 ROUV-NUMERO     PIC X(10).
      *          DESSIN DE RQUA-PERSONNE
                 15 ROUV-QUALITE    PIC X(12).
      *          DEJA CONTROLE PAR SPREFTYP
                 15 ROUV-TYPE       PIC X(1).
                    88 ROUV-CONSOMMATEUR   VALUE 'C'.
                    88 ROUV-TYPE-ADMIS     VALUES 'C' 'M' 'E'.
      *          POUR UNE SOCIETE : LES LIENS EN VIGUEUR
                 15 ROUV-REPRESENTANTS
                                    PIC 9(3).
                 15 ROUV-BENEFICIAIRES
                                    PIC 9(3).
      *       FONCTIONS R ET B. DESSIN DE RQUA-PERSONNE
              10 ROUV-PERSONNE      PIC X(12).
      *       FONCTION R : CE QUI JUSTIFIE LE POUVOIR
              10 ROUV-PIECE         PIC X(100).
      *       FONCTION B. TAUX : ECRITURE DE CPSOCTYP, 25.01
              10 ROUV-TITRE         PIC X(100).
                 88 ROUV-CAPITAL           VALUE 'C'.
                 88 ROUV-VOTES             VALUE 'V'.
                 88 ROUV-AUTRE-CONTROLE    VALUE 'A'.
                 88 ROUV-A-DEFAUT          VALUE 'D'.
              10 ROUV-TAUX          PIC X(100).
      *       LE BENEFICIAIRE EST-IL AUSSI UN REPRESENTANT ?
              10 ROUV-LIEN          PIC X(1).
                 88 ROUV-REPRESENTANT      VALUE 'O'.
                 88 ROUV-PAS-REPRESENTANT  VALUE 'N'.
      *       BENEFICIAIRES DE LA MEME LISTE A UN TITRE C, V OU A
              10 ROUV-AUTRES        PIC 9(3).
      *    PEUT AUSSI RENDRE UN MOTIF DE SPREFQUA OU DE SPREFIDE
           05 ROUV-RC               PIC 9(4).
              88 ROUV-OK                   VALUE 0000.
              88 ROUV-APPEL-KO             VALUE 0029.
              88 ROUV-SANS-REPRESENTANT    VALUE 0701.
              88 ROUV-SANS-BENEFICIAIRE    VALUE 0702.
              88 ROUV-TAUX-TROP-BAS        VALUE 0703.
              88 ROUV-DEFAUT-INUTILE       VALUE 0704.
              88 ROUV-POUVOIR-SANS-PIECE   VALUE 0705.
              88 ROUV-PAS-PHYSIQUE         VALUE 0706.
              88 ROUV-DEFAUT-KO            VALUE 0707.
              88 ROUV-TAUX-KO              VALUE 0708.
              88 ROUV-TITRE-KO             VALUE 0709.
              88 ROUV-CONVENTION-A-VENIR   VALUE 1301.
              88 ROUV-NOMBRE-KO            VALUE 1302.
              88 ROUV-SOCIETE-NON-SEULE    VALUE 1303.
              88 ROUV-FORME-KO             VALUE 1305.
              88 ROUV-CONVENTION-KO        VALUE 1306.
              88 ROUV-TROP-DE-TITULAIRES   VALUE 1401.
              88 ROUV-DEUX-FOIS-LA-MEME    VALUE 1402.
              88 ROUV-PAS-CONSOMMATEUR     VALUE 1403.
