      *----------------------------------------------------------------*
      * CPSOCENV - PARAMETRES D'APPEL DU SOUS-PROGRAMME DASOCENV
      * SOCLE - ENVOIS DES CONTRATS D'ECHANGE (SOC-RG-17)
      *----------------------------------------------------------------*
       01  SENV-PARMS.
           05 SENV-FONCTION         PIC X(1).
              88 SENV-LIRE-DERNIER          VALUE 'D'.
              88 SENV-RELIRE                VALUE 'L'.
              88 SENV-ENREGISTRER           VALUE 'A'.
              88 SENV-NOTER-ECRIT           VALUE 'E'.
      *       UN APPEL PAR ENREGISTREMENT DU FICHIER, DANS L'ORDRE.
      *       SENV-EMPREINTE A ESPACES AU PREMIER APPEL
              88 SENV-CUMULER-EMPREINTE     VALUE 'H'.
           05 SENV-CONTRAT          PIC X(10).
           05 SENV-EMETTEUR         PIC X(3).
           05 SENV-NUMERO           PIC 9(9).
           05 SENV-DATE             PIC X(8).
           05 SENV-EMPREINTE        PIC X(64).
           05 SENV-PASSAGE          PIC 9(18).
           05 SENV-ECRIT            PIC X(1).
              88 SENV-EST-ECRIT             VALUE 'O'.
           05 SENV-LIGNE            PIC X(120).
