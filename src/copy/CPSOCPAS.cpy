      *----------------------------------------------------------------*
      * CPSOCPAS - PARAMETRES D'APPEL DU SOUS-PROGRAMME DASOCPAS
      * SOCLE - PASSAGES DES TRAITEMENTS (SOC-RG-05 ET SOC-RG-19)
      *----------------------------------------------------------------*
       01  SPAS-PARMS.
           05 SPAS-FONCTION         PIC X(1).
              88 SPAS-DEBUTER               VALUE 'D'.
              88 SPAS-FINIR                 VALUE 'F'.
      *       PREMIER TRAITEMENT EN CAUSE APRES SPAS-TRAIT, A ESPACES
      *       AU PREMIER APPEL
              88 SPAS-MANQUANT-SUIVANT      VALUE 'M'.
      *       LE DERNIER PASSAGE REUSSI DE SPAS-TRAIT, A LA DATE
      *       OUVERTE, EST RENDU FAUX PAR LE PASSAGE SPAS-NUMERO.
      *       04 : AUCUN, OU DEJA A REFAIRE
              88 SPAS-RENDRE-A-REFAIRE      VALUE 'I'.
           05 SPAS-NUMERO           PIC 9(18).
           05 SPAS-TRAIT            PIC X(8).
           05 SPAS-VERSION          PIC X(11).
      *    DEBUTER REND LA DATE OUVERTE, A ESPACES S'IL N'Y EN A PAS
           05 SPAS-DATE             PIC X(8).
           05 SPAS-CODE             PIC 9(2).
           05 SPAS-LUS              PIC 9(18).
           05 SPAS-ECRITS           PIC 9(18).
           05 SPAS-MOTIF            PIC X(1).
              88 SPAS-ABSENT                VALUE 'A'.
              88 SPAS-SANS-FIN              VALUE 'S'.
              88 SPAS-EN-ECHEC              VALUE 'E'.
              88 SPAS-A-REFAIRE             VALUE 'R'.
