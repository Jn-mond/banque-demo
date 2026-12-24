      *----------------------------------------------------------------*
      * CPSOCEJO - ENREGISTREMENT DU CONTRAT JOURNEE 1.0
      * PARTIE FIXE, POSITIONS 1 A 25. LA SUITE EST EN RESERVE.
      *----------------------------------------------------------------*
       01  SEJO-ENR.
           05 SEJO-TYPE             PIC X(1).
              88 SEJO-EST-JOURNEE           VALUE '1'.
      *    DATES AU FORMAT AAAAMMJJ
           05 SEJO-OUVERTE          PIC X(8).
           05 SEJO-PRECEDENTE       PIC X(8).
      *    TANT QUE LE CALENDRIER N'A PAS DE JOUR SUIVANT
           05 SEJO-SUIVANTE         PIC X(8).
              88 SEJO-SUIVANTE-INCONNUE     VALUE '00000000'.
