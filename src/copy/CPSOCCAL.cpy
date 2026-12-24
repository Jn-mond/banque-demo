      *----------------------------------------------------------------*
      * CPSOCCAL - PARAMETRES D'APPEL DU SOUS-PROGRAMME DASOCCAL
      * SOCLE - CALENDRIER (SOC-RG-02, 07, 08 ET 09)
      *----------------------------------------------------------------*
       01  SCAL-PARMS.
           05 SCAL-FONCTION         PIC X(1).
              88 SCAL-LIRE                  VALUE 'L'.
              88 SCAL-OUVRABLE-SUIVANT      VALUE 'S'.
              88 SCAL-OUVRABLE-PRECEDENT    VALUE 'P'.
              88 SCAL-CONNU-SUIVANT         VALUE 'N'.
              88 SCAL-DERNIER-CONNU         VALUE 'D'.
              88 SCAL-POSER                 VALUE 'A'.
           05 SCAL-DATE             PIC X(8).
           05 SCAL-TROUVEE          PIC X(8).
           05 SCAL-OUVRE            PIC X(1).
