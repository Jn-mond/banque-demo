      *----------------------------------------------------------------*
      * CPSOCDAT - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPSOCDAT
      * SOCLE - CONTROLE D'UNE DATE ET NUMERO DE JOUR
      *----------------------------------------------------------------*
       01  SDAT-PARMS.
      *    DATE AAAAMMJJ A CONTROLER
           05 SDAT-DATE             PIC X(8).
           05 SDAT-DATE-N REDEFINES SDAT-DATE
                                    PIC 9(8).
           05 SDAT-DATE-ZONES REDEFINES SDAT-DATE.
              10 SDAT-AAAA          PIC 9(4).
              10 SDAT-MM            PIC 9(2).
              10 SDAT-JJ            PIC 9(2).
      *    COMPTE RENDU : 00 = DATE REELLE
           05 SDAT-RC               PIC 9(2).
              88 SDAT-OK                    VALUE 00.
              88 SDAT-NON-NUMERIQUE         VALUE 51.
              88 SDAT-ANNEE-KO              VALUE 52.
              88 SDAT-MOIS-KO               VALUE 53.
              88 SDAT-JOUR-KO               VALUE 54.
      *    NUMERO DE JOUR (1 = LUNDI 01/01/1601), 0 SI DATE REFUSEE
           05 SDAT-JOUR             PIC S9(9) COMP.
