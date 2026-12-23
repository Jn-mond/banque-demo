       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPSOCTYP.
      *----------------------------------------------------------------*
      * SOCLE - UNE VALEUR DE PARAMETRE RESPECTE SON TYPE ET SES BORNES
      * REGLE   : SOC-RG-12
      * SOURCE  : DECISION DU PROJET. ECRITURES ADMISES : VOIR CPSOCTYP
      *
      * NOMBRE, MONTANT ET DATE SONT CONVERTIS DANS LA MEME ZONE
      * NUMERIQUE, PUIS COMPARES. RIEN N'EST INTERPRETE : UNE ECRITURE
      * DIFFERENTE DE LA FORME ADMISE EST REFUSEE.
      *----------------------------------------------------------------*
       DATA DIVISION.
       LOCAL-STORAGE SECTION.
      *    TEXTE A CONVERTIR, SUIVI D'ESPACES POUR LIRE AU-DELA
       01  L-TEXTE                  PIC X(60).
       01  L-LECTURE                PIC X(1).
           88 L-LISIBLE                      VALUE 'O'.
           88 L-ILLISIBLE                    VALUE 'N'.
       01  L-SIGNE                  PIC X(1).
           88 L-NEGATIF                      VALUE '-'.
       01  L-POSITIONS.
           05 L-DEBUT               PIC S9(4) COMP.
           05 L-POSITION            PIC S9(4) COMP.
           05 L-NB-CHIFFRES         PIC S9(4) COMP.
              88 L-LONGUEUR-ADMISE           VALUES 1 THRU 13.
       01  L-ZONES.
           05 L-ENTIER              PIC 9(13).
           05 L-CENTIMES            PIC 9(2).
       01  L-ABSOLU REDEFINES L-ZONES
                                    PIC 9(13)V9(2).
       01  L-NOMBRE                 PIC S9(13)V9(2) COMP-3.
       01  L-MINI                   PIC S9(13)V9(2) COMP-3.
       01  L-MAXI                   PIC S9(13)V9(2) COMP-3.
       COPY CPSOCDAT.
       LINKAGE SECTION.
       COPY CPSOCTYP.
       PROCEDURE DIVISION USING STYP-PARMS.
       0000-PRINCIPAL.
           SET STYP-OK TO TRUE
           EVALUATE TRUE
              WHEN STYP-NOMBRE
              WHEN STYP-MONTANT
              WHEN STYP-DATE
                 PERFORM 1000-LIRE-LES-BORNES
                 IF STYP-OK
                    PERFORM 1100-COMPARER-LA-VALEUR
                 END-IF
              WHEN STYP-TEXTE
                 PERFORM 3000-CONTROLER-TEXTE
              WHEN OTHER
                 SET STYP-TYPE-KO TO TRUE
           END-EVALUATE
           GOBACK.

       1000-LIRE-LES-BORNES.
           MOVE STYP-MINI TO L-TEXTE
           PERFORM 2000-CONVERTIR
           MOVE L-NOMBRE TO L-MINI
           IF L-LISIBLE
              MOVE STYP-MAXI TO L-TEXTE
              PERFORM 2000-CONVERTIR
              MOVE L-NOMBRE TO L-MAXI
           END-IF
           IF L-ILLISIBLE OR L-MINI > L-MAXI
              SET STYP-DEFINITION-KO TO TRUE
           END-IF.

       1100-COMPARER-LA-VALEUR.
           MOVE STYP-VALEUR TO L-TEXTE
           PERFORM 2000-CONVERTIR
           EVALUATE TRUE
              WHEN L-ILLISIBLE
                 SET STYP-FORMAT-KO TO TRUE
              WHEN L-NOMBRE < L-MINI
                 SET STYP-TROP-PETIT TO TRUE
              WHEN L-NOMBRE > L-MAXI
                 SET STYP-TROP-GRAND TO TRUE
              WHEN OTHER
                 SET STYP-OK TO TRUE
           END-EVALUATE.

      *    L-TEXTE VERS L-NOMBRE. L-NOMBRE VAUT 0 SI C'EST ILLISIBLE.
       2000-CONVERTIR.
           SET L-ILLISIBLE TO TRUE
           MOVE 0 TO L-NOMBRE
           MOVE 0 TO L-ABSOLU
           IF STYP-DATE
              PERFORM 2100-CONVERTIR-DATE
           ELSE
              PERFORM 2200-CONVERTIR-NOMBRE
           END-IF.

       2100-CONVERTIR-DATE.
           MOVE L-TEXTE (1:8) TO SDAT-DATE
           CALL 'SPSOCDAT' USING SDAT-PARMS
           IF SDAT-OK AND L-TEXTE (9:) = SPACES
              MOVE SDAT-DATE-N TO L-NOMBRE
              SET L-LISIBLE TO TRUE
           END-IF.

       2200-CONVERTIR-NOMBRE.
           MOVE L-TEXTE (1:1) TO L-SIGNE
           IF L-NEGATIF
              MOVE 2 TO L-DEBUT
           ELSE
              MOVE 1 TO L-DEBUT
           END-IF
           MOVE 0 TO L-NB-CHIFFRES
           PERFORM VARYING L-POSITION FROM L-DEBUT BY 1
              UNTIL L-TEXTE (L-POSITION:1) IS NOT NUMERIC
                 OR L-POSITION > 50
              ADD 1 TO L-NB-CHIFFRES
           END-PERFORM
           IF L-LONGUEUR-ADMISE
              MOVE L-TEXTE (L-DEBUT:L-NB-CHIFFRES) TO L-ENTIER
              PERFORM 2210-CONTROLER-LA-SUITE
              PERFORM 2220-REFUSER-ZERO-INUTILE
           END-IF
           IF L-LISIBLE
              IF L-NEGATIF
                 SUBTRACT L-ABSOLU FROM 0 GIVING L-NOMBRE
              ELSE
                 MOVE L-ABSOLU TO L-NOMBRE
              END-IF
           END-IF.

      *    L-POSITION EST LE PREMIER CARACTERE APRES LES CHIFFRES.
       2210-CONTROLER-LA-SUITE.
           IF STYP-NOMBRE
              IF L-TEXTE (L-POSITION:) = SPACES
                 SET L-LISIBLE TO TRUE
              END-IF
           ELSE
              IF L-TEXTE (L-POSITION:1) = '.'
                 AND L-TEXTE (L-POSITION + 1:2) IS NUMERIC
                 AND L-TEXTE (L-POSITION + 3:) = SPACES
                 MOVE L-TEXTE (L-POSITION + 1:2) TO L-CENTIMES
                 SET L-LISIBLE TO TRUE
              END-IF
           END-IF.

      *    REFUSE 030, 00.50 ET -0.
       2220-REFUSER-ZERO-INUTILE.
           IF L-TEXTE (L-DEBUT:1) = '0' AND L-NB-CHIFFRES > 1
              SET L-ILLISIBLE TO TRUE
           END-IF
           IF L-NEGATIF AND L-ABSOLU = 0
              SET L-ILLISIBLE TO TRUE
           END-IF.

       3000-CONTROLER-TEXTE.
           EVALUATE TRUE
              WHEN STYP-VALEUR (1:1) = SPACE
                 SET STYP-FORMAT-KO TO TRUE
              WHEN NOT STYP-DANS-LA-LISTE
                 SET STYP-HORS-LISTE TO TRUE
              WHEN OTHER
                 SET STYP-OK TO TRUE
           END-EVALUATE.
