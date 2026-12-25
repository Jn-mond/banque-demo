       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPREFCLE.
      *----------------------------------------------------------------*
      * REFERENTIEL - ECRITURE QUI SERT A COMPARER DEUX IDENTITES
      * REGLE   : REF-RG-08
      * SOURCE  : DECISION DU PROJET
      *
      * MAJUSCULES SANS ACCENT. TIRET ET APOSTROPHE DEVIENNENT UN
      * ESPACE, ET PLUSIEURS ESPACES N'EN FONT QU'UN.
      * LES LETTRES ACCENTUEES SONT CELLES DE L'ISO 8859-15.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
      *    LES DEUX TABLES SE LISENT LIGNE A LIGNE.
       01  W-LETTRES.
           05 FILLER PIC X(13) VALUE 'abcdefghijklm'.
           05 FILLER PIC X(13) VALUE 'nopqrstuvwxyz'.
           05 FILLER PIC X(12) VALUE X'C0C1C2C3C4C5E0E1E2E3E4E5'.
           05 FILLER PIC X(2)  VALUE X'C7E7'.
           05 FILLER PIC X(8)  VALUE X'C8C9CACBE8E9EAEB'.
           05 FILLER PIC X(8)  VALUE X'CCCDCECFECEDEEEF'.
           05 FILLER PIC X(4)  VALUE X'D0F0D1F1'.
           05 FILLER PIC X(12) VALUE X'D2D3D4D5D6D8F2F3F4F5F6F8'.
           05 FILLER PIC X(8)  VALUE X'D9DADBDCF9FAFBFC'.
           05 FILLER PIC X(4)  VALUE X'DDFDFFBE'.
           05 FILLER PIC X(4)  VALUE X'A6A8B4B8'.
           05 FILLER PIC X(2)  VALUE '-'''.
       01  W-AVANT REDEFINES W-LETTRES
                                    PIC X(90).
       01  W-LETTRES-SIMPLES.
           05 FILLER PIC X(13) VALUE 'ABCDEFGHIJKLM'.
           05 FILLER PIC X(13) VALUE 'NOPQRSTUVWXYZ'.
           05 FILLER PIC X(12) VALUE 'AAAAAAAAAAAA'.
           05 FILLER PIC X(2)  VALUE 'CC'.
           05 FILLER PIC X(8)  VALUE 'EEEEEEEE'.
           05 FILLER PIC X(8)  VALUE 'IIIIIIII'.
           05 FILLER PIC X(4)  VALUE 'DDNN'.
           05 FILLER PIC X(12) VALUE 'OOOOOOOOOOOO'.
           05 FILLER PIC X(8)  VALUE 'UUUUUUUU'.
           05 FILLER PIC X(4)  VALUE 'YYYY'.
           05 FILLER PIC X(4)  VALUE 'SSZZ'.
           05 FILLER PIC X(2)  VALUE SPACES.
       01  W-APRES REDEFINES W-LETTRES-SIMPLES
                                    PIC X(90).
       LOCAL-STORAGE SECTION.
       01  L-TEXTE                  PIC X(70).
       01  L-ECRITURE               PIC X(140).
       01  L-POSITION               PIC S9(4) COMP.
       01  L-LONGUEUR               PIC S9(4) COMP.
       01  L-LETTRES                PIC X(2).
       01  L-ESPACE                 PIC X(1).
           88 L-ESPACE-A-ECRIRE              VALUE 'O'.
           88 L-SANS-ESPACE                  VALUE 'N'.
       LINKAGE SECTION.
       COPY CPREFCLE.
       PROCEDURE DIVISION USING RCLE-PARMS.
       0000-PRINCIPAL.
           SET RCLE-OK TO TRUE
           MOVE SPACES TO RCLE-CLE
           MOVE RCLE-NOM TO L-TEXTE
           PERFORM 1000-SIMPLIFIER
           MOVE L-ECRITURE TO RCLE-CLE-NOM
           MOVE RCLE-PRENOMS TO L-TEXTE
           PERFORM 1000-SIMPLIFIER
           MOVE L-ECRITURE TO RCLE-CLE-PRENOMS
           MOVE RCLE-COMMUNE TO L-TEXTE
           PERFORM 1000-SIMPLIFIER
           MOVE L-ECRITURE TO RCLE-CLE-COMMUNE
           MOVE RCLE-NAISSANCE TO RCLE-CLE-NAISSANCE
           MOVE RCLE-PAYS TO RCLE-CLE-PAYS
           IF RCLE-NAISSANCE IS NOT NUMERIC OR RCLE-PAYS = SPACES
              SET RCLE-APPEL-KO TO TRUE
           END-IF
           IF NOT RCLE-OK
              MOVE SPACES TO RCLE-CLE
           END-IF
           GOBACK.

      *    UNE DONNEE SANS RIEN A COMPARER RENDRAIT EGALES DEUX
      *    PERSONNES DIFFERENTES : ELLE EST REFUSEE.
       1000-SIMPLIFIER.
           INSPECT L-TEXTE CONVERTING W-AVANT TO W-APRES
           MOVE SPACES TO L-ECRITURE
           MOVE 0 TO L-LONGUEUR
           SET L-SANS-ESPACE TO TRUE
           PERFORM 1100-ECRIRE-UN-CARACTERE
              VARYING L-POSITION FROM 1 BY 1 UNTIL L-POSITION > 70
           IF L-LONGUEUR = 0
              SET RCLE-APPEL-KO TO TRUE
           END-IF.

      *    LES LETTRES QUI EN DONNENT DEUX : AE, OE, TH ET SS.
       1100-ECRIRE-UN-CARACTERE.
           EVALUATE L-TEXTE (L-POSITION:1)
              WHEN SPACE
                 IF L-LONGUEUR > 0
                    SET L-ESPACE-A-ECRIRE TO TRUE
                 END-IF
              WHEN X'C6'
              WHEN X'E6'
                 MOVE 'AE' TO L-LETTRES
                 PERFORM 1200-AJOUTER
              WHEN X'BC'
              WHEN X'BD'
                 MOVE 'OE' TO L-LETTRES
                 PERFORM 1200-AJOUTER
              WHEN X'DE'
              WHEN X'FE'
                 MOVE 'TH' TO L-LETTRES
                 PERFORM 1200-AJOUTER
              WHEN X'DF'
                 MOVE 'SS' TO L-LETTRES
                 PERFORM 1200-AJOUTER
              WHEN OTHER
                 MOVE L-TEXTE (L-POSITION:1) TO L-LETTRES
                 PERFORM 1200-AJOUTER
           END-EVALUATE.

       1200-AJOUTER.
           IF L-ESPACE-A-ECRIRE
              ADD 1 TO L-LONGUEUR
              SET L-SANS-ESPACE TO TRUE
           END-IF
           ADD 1 TO L-LONGUEUR
           MOVE L-LETTRES (1:1) TO L-ECRITURE (L-LONGUEUR:1)
           IF L-LETTRES (2:1) NOT = SPACE
              ADD 1 TO L-LONGUEUR
              MOVE L-LETTRES (2:1) TO L-ECRITURE (L-LONGUEUR:1)
           END-IF.
