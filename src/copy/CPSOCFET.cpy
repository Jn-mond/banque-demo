      *----------------------------------------------------------------*
      * CPSOCFET - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPSOCFET
      * SOCLE - T2 EST-IL NORMALEMENT OUVERT CE JOUR-LA ? (SOC-RG-07)
      *----------------------------------------------------------------*
       01  SFET-PARMS.
      *    DATE AAAAMMJJ
           05 SFET-DATE             PIC X(8).
      *    COMPTE RENDU : 00 = REPONSE DONNEE
           05 SFET-RC               PIC 9(2).
              88 SFET-OK                    VALUE 00.
              88 SFET-DATE-KO               VALUE 61.
      *    REPONSE, A ESPACE SI LA DATE EST REFUSEE
           05 SFET-REPONSE          PIC X(1).
              88 SFET-OUVRABLE              VALUE 'O'.
              88 SFET-NON-OUVRABLE          VALUE 'N'.
              88 SFET-SANS-REPONSE          VALUE ' '.
