      *----------------------------------------------------------------*
      * CPSOCJOU - PARAMETRES D'APPEL DU SOUS-PROGRAMME DASOCJOU
      * SOCLE - JOURNEE OUVERTE (SOC-RG-01 A 04 ET SOC-RG-06)
      *----------------------------------------------------------------*
       01  SJOU-PARMS.
           05 SJOU-FONCTION         PIC X(1).
              88 SJOU-LIRE                  VALUE 'L'.
      *       LA DATE NE CHANGE PLUS JUSQU'A LA FIN DE LA TRANSACTION
              88 SJOU-RETENIR               VALUE 'R'.
      *       DE PLUS, PERSONNE D'AUTRE NE PEUT LA RETENIR
              88 SJOU-VERROUILLER           VALUE 'V'.
              88 SJOU-CHERCHER-FERMEE       VALUE 'F'.
              88 SJOU-AVANCER               VALUE 'A'.
              88 SJOU-OUVRIR                VALUE 'O'.
           05 SJOU-DATE             PIC X(8).
           05 SJOU-SUIVANTE         PIC X(8).
           05 SJOU-PASSAGE          PIC 9(18).
