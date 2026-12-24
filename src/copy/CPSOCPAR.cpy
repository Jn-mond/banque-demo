      *----------------------------------------------------------------*
      * CPSOCPAR - PARAMETRES D'APPEL DU SOUS-PROGRAMME DASOCPAR
      * SOCLE - PARAMETRES (SOC-RG-10, 11 ET 12)
      *----------------------------------------------------------------*
       01  SPAR-PARMS.
           05 SPAR-FONCTION         PIC X(1).
              88 SPAR-LIRE-DEFINITION       VALUE 'D'.
              88 SPAR-CHERCHER-TEXTE        VALUE 'T'.
              88 SPAR-LIRE-EN-VIGUEUR       VALUE 'V'.
              88 SPAR-AJOUTER               VALUE 'A'.
              88 SPAR-ANNULER               VALUE 'X'.
           05 SPAR-CODE             PIC X(16).
           05 SPAR-TYPE             PIC X(1).
           05 SPAR-MINI             PIC X(50).
           05 SPAR-MAXI             PIC X(50).
      *    DATE COMPTABLE POUR LIRE, DATE D'EFFET POUR CHANGER
           05 SPAR-DATE             PIC X(8).
           05 SPAR-EFFET            PIC X(8).
           05 SPAR-VALEUR           PIC X(50).
           05 SPAR-ACTION           PIC X(21).
