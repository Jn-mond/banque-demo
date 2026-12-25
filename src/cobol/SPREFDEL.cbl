       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPREFDEL.
      *----------------------------------------------------------------*
      * REFERENTIEL - DELAIS COMPTES EN MOIS
      * REGLE   : REF-RG-05, TROIS MOIS D'UN EXTRAIT DE REGISTRE
      * SOURCE  : DECISION DU PROJET POUR UN JOUR QUI N'EXISTE PAS
      *
      * MEME JOUR, TANT DE MOIS PLUS TARD. S'IL N'EXISTE PAS, LE DELAI
      * FINIT LE PREMIER JOUR DU MOIS SUIVANT. DB2, LUI, REND LE DERNIER
      * JOUR DU MOIS : CE CALCUL N'EST JAMAIS FAIT PAR LA BASE.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-MOIS-EXTRAIT           PIC 9(2) VALUE 3.
       LOCAL-STORAGE SECTION.
       01  L-ANNEE                  PIC 9(5).
       01  L-MOIS                   PIC 9(3).
       COPY CPSOCDAT.
       LINKAGE SECTION.
       COPY CPREFDEL.
       PROCEDURE DIVISION USING RDEL-PARMS.
       0000-PRINCIPAL.
           SET RDEL-OK TO TRUE
           MOVE SPACES TO RDEL-RESULTAT
           MOVE RDEL-DATE TO SDAT-DATE
           CALL 'SPSOCDAT' USING SDAT-PARMS
           IF SDAT-OK AND RDEL-FIN-EXTRAIT
              MOVE SDAT-AAAA TO L-ANNEE
              ADD W-MOIS-EXTRAIT SDAT-MM GIVING L-MOIS
              PERFORM 1000-CHERCHER-LE-JOUR
           ELSE
              SET RDEL-APPEL-KO TO TRUE
           END-IF
           GOBACK.

       1000-CHERCHER-LE-JOUR.
           IF L-MOIS > 12
              SUBTRACT 12 FROM L-MOIS
              ADD 1 TO L-ANNEE
           END-IF
           IF L-ANNEE > 9999
              SET RDEL-APPEL-KO TO TRUE
           ELSE
              MOVE L-ANNEE TO SDAT-AAAA
              MOVE L-MOIS TO SDAT-MM
              CALL 'SPSOCDAT' USING SDAT-PARMS
              IF NOT SDAT-OK
                 PERFORM 1100-PASSER-AU-MOIS-SUIVANT
              END-IF
              MOVE SDAT-DATE TO RDEL-RESULTAT
           END-IF.

      *    DECEMBRE A 31 JOURS : LE MOIS SUIVANT EST DE LA MEME ANNEE.
       1100-PASSER-AU-MOIS-SUIVANT.
           ADD 1 TO SDAT-MM
           MOVE 1 TO SDAT-JJ.
