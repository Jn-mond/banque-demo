      *----------------------------------------------------------------*
      * CPSOCATT - PARAMETRES D'APPEL DU SOUS-PROGRAMME DASOCATT
      * SOCLE - TRAITEMENTS ATTENDUS (SOC-RG-05)
      *----------------------------------------------------------------*
       01  SATT-PARMS.
           05 SATT-FONCTION         PIC X(1).
              88 SATT-LIRE-DERNIERE         VALUE 'L'.
              88 SATT-AJOUTER               VALUE 'A'.
              88 SATT-METTRE-FIN            VALUE 'F'.
           05 SATT-TRAIT            PIC X(8).
           05 SATT-DEBUT            PIC X(8).
      *    DERNIER JOUR ATTENDU, A ESPACES S'IL N'Y EN A PAS
           05 SATT-FIN              PIC X(8).
           05 SATT-ACTION           PIC X(21).
