      *----------------------------------------------------------------*
      * CPREFJUS - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFJUS
      * REFERENTIEL - JUSTIFICATIF VALABLE A UNE DATE (REF-RG-05)
      *----------------------------------------------------------------*
       01  RJUS-PARMS.
           05 RJUS-ENTREE.
              10 RJUS-GENRE         PIC X(1).
                 88 RJUS-PHYSIQUE           VALUE 'P'.
                 88 RJUS-SOCIETE            VALUE 'S'.
      *       DATE COMPTABLE DE LA VERIFICATION
              10 RJUS-VERIFICATION  PIC X(8).
              10 RJUS-JUSTIFICATIF.
                 15 RJUS-TYPE       PIC X(100).
                    88 RJUS-PIECE-IDENTITE  VALUES 'CNI' 'PAS' 'TSE'.
                    88 RJUS-EXTRAIT         VALUE 'EXT'.
                 15 RJUS-NUMERO     PIC X(100).
                 15 RJUS-PAYS       PIC X(100).
      *          PIECE D'IDENTITE : FIN DE VALIDITE. EXTRAIT : SA DATE
                 15 RJUS-DATE       PIC X(100).
      *    PEUT AUSSI RENDRE UN MOTIF DE SPREFIDE : 1001, 1002 OU 1004
           05 RJUS-RC               PIC 9(4).
              88 RJUS-OK                    VALUE 0000.
              88 RJUS-APPEL-KO              VALUE 0022.
              88 RJUS-PERIME                VALUE 0501.
              88 RJUS-TROP-VIEUX            VALUE 0502.
              88 RJUS-TYPE-KO               VALUE 0503.
              88 RJUS-INCOMPLET             VALUE 0504.
              88 RJUS-A-VENIR               VALUE 0505.
              88 RJUS-DATE-KO               VALUE 0506.
