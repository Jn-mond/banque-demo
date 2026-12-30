      *----------------------------------------------------------------*
      * CPREFQUA - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFQUA
      * REFERENTIEL - UNE PERSONNE PEUT-ELLE TENIR UN ROLE ?
      * (REF-RG-04, 06, 13 ET 21)
      *
      * AGIR    : ETRE TITULAIRE, MANDATAIRE OU REPRESENTANT LEGAL
      * EXISTER : ETRE BENEFICIAIRE EFFECTIF
      *----------------------------------------------------------------*
       01  RQUA-PARMS.
           05 RQUA-ENTREE.
              10 RQUA-FONCTION      PIC X(1).
                 88 RQUA-AGIR              VALUE 'A'.
                 88 RQUA-EXISTER           VALUE 'E'.
      *       LA JOURNEE OUVERTE
              10 RQUA-DATE          PIC X(8).
      *       DESSIN REPRIS PAR CPREFOUV ET CPREFMAN : 12 POSITIONS
              10 RQUA-PERSONNE.
                 15 RQUA-CONNAISSANCE
                                    PIC X(1).
                    88 RQUA-CONNUE         VALUE 'O'.
                    88 RQUA-INCONNUE       VALUE 'N'.
      *          LA SUITE N'EST LUE QUE POUR UNE PERSONNE CONNUE
                 15 RQUA-GENRE      PIC X(1).
                    88 RQUA-PHYSIQUE       VALUE 'P'.
                    88 RQUA-SOCIETE        VALUE 'S'.
                 15 RQUA-DECES      PIC X(1).
                    88 RQUA-DECEDEE        VALUE 'O'.
                    88 RQUA-VIVANTE        VALUE 'N'.
                 15 RQUA-VERIFICATION
                                    PIC X(1).
                    88 RQUA-VERIFIEE       VALUE 'O'.
                    88 RQUA-SANS-VERIFICATION VALUE 'N'.
      *          A ESPACES POUR UNE SOCIETE
                 15 RQUA-NAISSANCE  PIC X(8).
      *    PEUT AUSSI RENDRE LE MOTIF 0401 DE SPREFAGE
           05 RQUA-RC               PIC 9(4).
              88 RQUA-OK                   VALUE 0000.
              88 RQUA-APPEL-KO             VALUE 0028.
              88 RQUA-NON-VERIFIEE         VALUE 0601.
              88 RQUA-PERSONNE-KO          VALUE 1304.
