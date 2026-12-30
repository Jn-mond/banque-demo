      *----------------------------------------------------------------*
      * CPREFETA - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFETA
      * REFERENTIEL - ETAT ET FORME D'UN COMPTE, CLOTURE
      * (REF-RG-15, 16 ET 22 A 25)
      *----------------------------------------------------------------*
       01  RETA-PARMS.
           05 RETA-ENTREE.
              10 RETA-FONCTION      PIC X(1).
                 88 RETA-MODIFIER          VALUE 'M'.
                 88 RETA-DENONCER          VALUE 'D'.
                 88 RETA-CLOTURE-CLIENT    VALUE 'C'.
                 88 RETA-CLOTURE-BANQUE    VALUE 'B'.
                 88 RETA-RETIRER           VALUE 'R'.
                 88 RETA-CLORE             VALUE 'F'.
      *       LA JOURNEE OUVERTE
              10 RETA-DATE          PIC X(8).
      *       LE COMPTE AUJOURD'HUI
              10 RETA-ETAT          PIC X(1).
                 88 RETA-OUVERT            VALUE 'O'.
                 88 RETA-EN-CLOTURE        VALUE 'E'.
                 88 RETA-CLOS              VALUE 'C'.
              10 RETA-FORME         PIC X(1).
                 88 RETA-INDIVIDUEL        VALUE 'I'.
                 88 RETA-JOINT             VALUE 'J'.
                 88 RETA-INDIVIS           VALUE 'N'.
      *       FONCTIONS D, C ET R : QUI A DONNE SON ACCORD ?
              10 RETA-ACCORDS.
                 15 RETA-TITULAIRES PIC 9(2).
                    88 RETA-TITULAIRES-ADMIS VALUES 1 THRU 10.
                 15 RETA-D-ACCORD   PIC 9(2).
                 15 RETA-AUTRE      PIC X(1).
                    88 RETA-PAR-UN-AUTRE   VALUE 'O'.
                    88 RETA-SANS-AUTRE     VALUE 'N'.
      *       FONCTION C : LE PARAMETRE CPT-CLOT-JOURS
              10 RETA-JOURS         PIC 9(2).
      *       FONCTION B : LA DATE DE LA LETTRE
              10 RETA-LETTRE        PIC X(100).
      *       FONCTIONS B ET R
              10 RETA-PIECE         PIC X(100).
      *       FONCTIONS R ET F : LA DEMANDE DE CLOTURE EN COURS
              10 RETA-ORIGINE       PIC X(1).
                 88 RETA-PAR-LE-CLIENT     VALUE 'C'.
                 88 RETA-PAR-LA-BANQUE     VALUE 'B'.
              10 RETA-LIMITE        PIC X(8).
      *       FONCTION F
              10 RETA-BLOCAGE       PIC X(1).
                 88 RETA-BLOQUE            VALUE 'O'.
                 88 RETA-SANS-BLOCAGE      VALUE 'N'.
              10 RETA-SOLDE         PIC X(1).
                 88 RETA-SOLDE-NUL         VALUE 'O'.
                 88 RETA-SOLDE-NON-NUL     VALUE 'N'.
              10 RETA-ATTENTE       PIC X(1).
                 88 RETA-OPERATION-EN-ATTENTE VALUE 'O'.
                 88 RETA-RIEN-EN-ATTENTE   VALUE 'N'.
      *    LE COMPTE ENSUITE. A ESPACES SI LA DEMANDE EST REFUSEE
           05 RETA-SORTIE.
              10 RETA-ETAT-SUIVANT  PIC X(1).
                 88 RETA-VERS-OUVERT       VALUE 'O'.
                 88 RETA-VERS-CLOTURE      VALUE 'E'.
                 88 RETA-VERS-CLOS         VALUE 'C'.
              10 RETA-FORME-SUIVANTE
                                    PIC X(1).
                 88 RETA-VERS-INDIVIS      VALUE 'N'.
      *       CLIENT : DERNIER JOUR POUR CLORE. BANQUE : PREMIER JOUR
              10 RETA-LIMITE-CALCULEE
                                    PIC X(8).
      *    TOUS LES MOTIFS D'UN REFUS ; RC EST LE PREMIER
           05 RETA-NB-MOTIFS        PIC 9(1).
           05 RETA-MOTIF            PIC 9(4) OCCURS 5 TIMES.
      *    PEUT AUSSI RENDRE UN MOTIF DE SPREFIDE
           05 RETA-RC               PIC 9(4).
              88 RETA-OK                   VALUE 0000.
              88 RETA-APPEL-KO             VALUE 0031.
              88 RETA-PAS-TITULAIRE        VALUE 1501.
              88 RETA-PAS-JOINT            VALUE 1502.
              88 RETA-PASSAGE-INTERDIT     VALUE 1601.
              88 RETA-ACCORD-INCOMPLET     VALUE 2201.
              88 RETA-PREAVIS-NON-ECOULE   VALUE 2301.
              88 RETA-LETTRE-A-VENIR       VALUE 2302.
              88 RETA-LETTRE-ABSENTE       VALUE 2303.
              88 RETA-LETTRE-KO            VALUE 2304.
              88 RETA-PAS-EN-CLOTURE       VALUE 2401.
              88 RETA-COMPTE-BLOQUE        VALUE 2402.
              88 RETA-SOLDE-KO             VALUE 2403.
              88 RETA-ATTENTE-KO           VALUE 2404.
              88 RETA-COMPTE-CLOS          VALUE 2501.
