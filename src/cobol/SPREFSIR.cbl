       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPREFSIR.
      *----------------------------------------------------------------*
      * REFERENTIEL - UN SIREN EST-IL BIEN FORME ?
      * REGLE   : REF-RG-03
      * SOURCE  : S9 DE LA SPECIFICATION, FORMULE DE LUHN : EN PARTANT
      *           DE LA DROITE, UN CHIFFRE SUR DEUX EST DOUBLE, ET LA
      *           SOMME DES CHIFFRES OBTENUS EST UN MULTIPLE DE 10
      *
      * NEUF ZEROS ONT UNE CLE JUSTE MAIS NE DESIGNENT PERSONNE.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-ZEROS                  PIC X(9) VALUE '000000000'.
       LOCAL-STORAGE SECTION.
       01  L-RANG                   PIC S9(4) COMP.
       01  L-CHIFFRE                PIC 9(1).
       01  L-DOUBLE                 PIC 9(2).
       01  L-SOMME                  PIC 9(4) VALUE 0.
       LINKAGE SECTION.
       COPY CPREFSIR.
       PROCEDURE DIVISION USING RSIR-PARMS.
       0000-PRINCIPAL.
           EVALUATE TRUE
              WHEN RSIR-SIREN (1:9) IS NOT NUMERIC
              WHEN RSIR-SIREN (10:) NOT = SPACES
              WHEN RSIR-SIREN (1:9) = W-ZEROS
                 SET RSIR-FORMAT-KO TO TRUE
              WHEN OTHER
                 PERFORM 1000-CONTROLER-LA-CLE
           END-EVALUATE
           GOBACK.

       1000-CONTROLER-LA-CLE.
           PERFORM 1100-AJOUTER-UN-CHIFFRE
              VARYING L-RANG FROM 1 BY 1 UNTIL L-RANG > 9
           IF FUNCTION MOD (L-SOMME, 10) = 0
              SET RSIR-OK TO TRUE
           ELSE
              SET RSIR-CLE-KO TO TRUE
           END-IF.

      *    SUR NEUF CHIFFRES, LES RANGS PAIRS SONT CEUX A DOUBLER.
       1100-AJOUTER-UN-CHIFFRE.
           MOVE RSIR-SIREN (L-RANG:1) TO L-CHIFFRE
           IF FUNCTION MOD (L-RANG, 2) = 0
              ADD L-CHIFFRE L-CHIFFRE GIVING L-DOUBLE
              IF L-DOUBLE > 9
                 SUBTRACT 9 FROM L-DOUBLE
              END-IF
              ADD L-DOUBLE TO L-SOMME
           ELSE
              ADD L-CHIFFRE TO L-SOMME
           END-IF.
