      *----------------------------------------------------------------*
      * CPREFMAN - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFMAN
      * REFERENTIEL - DONNER UN MANDAT, LE FINIR, LE LIRE
      * (REF-RG-04, 06, 17 ET 18)
      *----------------------------------------------------------------*
       01  RMAN-PARMS.
           05 RMAN-ENTREE.
              10 RMAN-FONCTION      PIC X(1).
                 88 RMAN-DONNER            VALUE 'D'.
                 88 RMAN-REVOQUER          VALUE 'R'.
                 88 RMAN-RENONCER          VALUE 'N'.
                 88 RMAN-LIRE              VALUE 'A'.
      *       LA JOURNEE OUVERTE ; FONCTION A : LE JOUR DEMANDE
              10 RMAN-DATE          PIC X(8).
      *       FONCTIONS D, R ET N : QUI A DONNE SON ACCORD ?
              10 RMAN-ACCORDS.
                 15 RMAN-TITULAIRES PIC 9(2).
                    88 RMAN-TITULAIRES-ADMIS VALUES 1 THRU 10.
                 15 RMAN-D-ACCORD   PIC 9(2).
      *          FONCTION N. POUR D ET R, IL COMPTE COMME UN AUTRE
                 15 RMAN-MANDATAIRE PIC X(1).
                    88 RMAN-PAR-LE-MANDATAIRE VALUE 'O'.
                    88 RMAN-SANS-LE-MANDATAIRE VALUE 'N'.
                 15 RMAN-AUTRE      PIC X(1).
                    88 RMAN-PAR-UN-AUTRE   VALUE 'O'.
                    88 RMAN-SANS-AUTRE     VALUE 'N'.
      *       FONCTION D. DESSIN DE RQUA-PERSONNE
              10 RMAN-PERSONNE      PIC X(12).
              10 RMAN-LIEN          PIC X(1).
                 88 RMAN-DEJA-TITULAIRE    VALUE 'O'.
                 88 RMAN-PAS-TITULAIRE     VALUE 'N'.
              10 RMAN-MANDAT        PIC X(1).
                 88 RMAN-DEJA-EN-COURS     VALUE 'O'.
                 88 RMAN-PAS-EN-COURS      VALUE 'N'.
      *       LE MANDAT. DEBUT A ESPACES S'IL N'EXISTE PAS (R, N ET A)
              10 RMAN-DEBUT         PIC X(100).
      *       INCLUS, ET FACULTATIF
              10 RMAN-TERME         PIC X(100).
      *       R, N ET A : LE PREMIER JOUR SANS POUVOIR, OU ESPACES
              10 RMAN-FIN           PIC X(8).
      *    FONCTION A : A ESPACES SI L'APPEL EST REFUSE
           05 RMAN-POUVOIR          PIC X(1).
              88 RMAN-ACTIF                VALUE 'O'.
              88 RMAN-INACTIF              VALUE 'N'.
      *    PEUT AUSSI RENDRE UN MOTIF DE SPREFQUA
           05 RMAN-RC               PIC 9(4).
              88 RMAN-OK                   VALUE 0000.
              88 RMAN-APPEL-KO             VALUE 0030.
              88 RMAN-ACCORD-INCOMPLET     VALUE 1701.
              88 RMAN-DEBUT-PASSE          VALUE 1702.
              88 RMAN-TERME-AVANT-DEBUT    VALUE 1703.
              88 RMAN-MANDATAIRE-TITULAIRE VALUE 1704.
              88 RMAN-MANDAT-EN-DOUBLE     VALUE 1705.
              88 RMAN-DATE-KO              VALUE 1706.
              88 RMAN-DEJA-TERMINE         VALUE 1801.
              88 RMAN-PAS-AUTORISE         VALUE 1802.
              88 RMAN-AUCUN-MANDAT         VALUE 1803.
