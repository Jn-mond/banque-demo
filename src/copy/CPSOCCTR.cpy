      *----------------------------------------------------------------*
      * CPSOCCTR - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPSOCCTR
      * SOCLE - FICHIER D'ECHANGE COMPLET ET CONNU (SOC-RG-15, 16)
      *
      * TROIS APPELS : COMMENCER, UNE FOIS ; LIRE, POUR CHAQUE
      * ENREGISTREMENT ; TERMINER, A LA FIN DU FICHIER.
      * L'APPELANT NE MODIFIE PAS LA ZONE SCTR-SUIVI ENTRE DEUX APPELS.
      * UN FICHIER REFUSE LE RESTE JUSQU'AU PROCHAIN COMMENCER.
      *----------------------------------------------------------------*
       01  SCTR-PARMS.
           05 SCTR-FONCTION         PIC X(1).
              88 SCTR-COMMENCER             VALUE 'C'.
              88 SCTR-LIRE                  VALUE 'L'.
              88 SCTR-TERMINER              VALUE 'T'.
      *    COMMENCER : CE QUE LE LECTEUR CONNAIT
           05 SCTR-CONTRAT          PIC X(10).
           05 SCTR-MAJEURE          PIC 9(2).
      *    LIRE : L'ENREGISTREMENT, ET SON MONTANT OU ZERO
           05 SCTR-LIGNE            PIC X(120).
           05 SCTR-MONTANT          PIC S9(13)V9(2) COMP-3.
      *    REPONSE DE L'EN-TETE
           05 SCTR-EMETTEUR         PIC X(3).
           05 SCTR-DATE             PIC X(8).
           05 SCTR-NUMERO           PIC 9(9).
           05 SCTR-SUIVI.
              10 SCTR-ETAT          PIC X(1).
                 88 SCTR-ATTEND-EN-TETE     VALUE 'E'.
                 88 SCTR-DANS-LE-CORPS      VALUE 'D'.
                 88 SCTR-FIN-LUE            VALUE 'F'.
                 88 SCTR-ACCEPTE            VALUE 'A'.
                 88 SCTR-REFUSE             VALUE 'R'.
      *       DECIMAL : EN BINAIRE, LE MAXIMUM DEPEND DE L'OPTION TRUNC
              10 SCTR-NOMBRE        PIC S9(9) COMP-3.
              10 SCTR-TOTAL         PIC S9(15)V9(2) COMP-3.
              10 SCTR-RC            PIC 9(2).
                 88 SCTR-OK                 VALUE 00.
                 88 SCTR-MONTANT-KO         VALUE 79.
                 88 SCTR-APPEL-KO           VALUE 80.
                 88 SCTR-EN-TETE-ABSENT     VALUE 81.
                 88 SCTR-EN-TETE-KO         VALUE 82.
                 88 SCTR-CONTRAT-KO         VALUE 83.
                 88 SCTR-VERSION-KO         VALUE 84.
                 88 SCTR-TYPE-KO            VALUE 85.
                 88 SCTR-FIN-ABSENTE        VALUE 86.
                 88 SCTR-FIN-KO             VALUE 87.
                 88 SCTR-NOMBRE-KO          VALUE 88.
                 88 SCTR-TOTAL-KO           VALUE 89.
                 88 SCTR-APRES-LA-FIN       VALUE 78.
      *       CODE RETOUR DU TRAITEMENT : 0, 12 (ABIME) OU 16 (FAUX)
              10 SCTR-CODE          PIC 9(2).
                 88 SCTR-CODE-NORMAL        VALUE 00.
                 88 SCTR-CODE-ABIME         VALUE 12.
                 88 SCTR-CODE-FAUX          VALUE 16.
