       IDENTIFICATION DIVISION.
       PROGRAM-ID. PGREFAPP.
      *----------------------------------------------------------------*
      * REFERENTIEL - PILOTE DE TEST DES REGLES
      * LIT SUR L'ENTREE STANDARD, 200 POSITIONS AU PLUS :
      *   Dppppnnhh...  RANGE NN OCTETS, ECRITS EN HEXADECIMAL, A LA
      *                 POSITION PPPP DE LA ZONE D'ENTREE
      *   Ammm          APPELLE SPREFMMM, AFFICHE SA REPONSE, VIDE LA
      *                 ZONE D'ENTREE
      *   FIN           S'ARRETE
      * L'HEXADECIMAL FAIT PASSER LES 256 OCTETS.
      * LES LIGNES SONT ECRITES PAR TESTS/PYTHON/PILOTE_REF.PY.
      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-LIGNE.
           05 W-ORDRE               PIC X(1).
              88 W-RANGER                    VALUE 'D'.
              88 W-APPELER                   VALUE 'A'.
              88 W-FINI                      VALUE 'F'.
           05 W-SUITE               PIC X(199).
       01  W-RANGEMENT REDEFINES W-LIGNE.
           05 FILLER                PIC X(1).
           05 W-POSITION            PIC 9(4).
           05 W-NOMBRE              PIC 9(2).
           05 W-HEXA                PIC X(2) OCCURS 90 TIMES
                                    INDEXED BY IX-HEXA.
           05 FILLER                PIC X(13).
       01  W-APPEL REDEFINES W-LIGNE.
           05 FILLER                PIC X(1).
           05 W-MODULE              PIC X(3).
           05 FILLER                PIC X(196).
       01  W-ENTREE                 PIC X(1500) VALUE SPACES.
       01  W-CHIFFRES               PIC X(16) VALUE '0123456789ABCDEF'.
       01  W-DEMI-OCTETS.
           05 W-RANG                PIC 9(4) COMP.
           05 W-GAUCHE              PIC 9(4) COMP.
           05 W-DROITE              PIC 9(4) COMP.
       01  W-VALEUR                 PIC 9(4) COMP.
       01  W-OCTETS REDEFINES W-VALEUR.
           05 FILLER                PIC X(1).
           05 W-OCTET               PIC X(1).
       COPY CPREFSIR.
       COPY CPREFAGE.
       COPY CPREFDEL.
       COPY CPREFJUS.
       COPY CPREFCLE.
       COPY CPREFTYP.
       COPY CPREFIDE.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           PERFORM 1000-LIRE
           PERFORM 2000-TRAITER UNTIL W-FINI
           GOBACK.
       1000-LIRE.
           MOVE SPACES TO W-LIGNE
           ACCEPT W-LIGNE.
       2000-TRAITER.
           EVALUATE TRUE
              WHEN W-RANGER
                 PERFORM 2100-RANGER-UN-OCTET
                    VARYING IX-HEXA FROM 1 BY 1
                    UNTIL IX-HEXA > W-NOMBRE
              WHEN W-APPELER
                 PERFORM 3000-APPELER
                 MOVE SPACES TO W-ENTREE
              WHEN OTHER
                 DISPLAY 'ORDRE INCONNU'
                 SET W-FINI TO TRUE
           END-EVALUATE
           IF NOT W-FINI
              PERFORM 1000-LIRE
           END-IF.
       2100-RANGER-UN-OCTET.
           PERFORM VARYING W-RANG FROM 1 BY 1 UNTIL W-RANG > 16
              IF W-HEXA (IX-HEXA) (1:1) = W-CHIFFRES (W-RANG:1)
                 COMPUTE W-GAUCHE = W-RANG - 1
              END-IF
              IF W-HEXA (IX-HEXA) (2:1) = W-CHIFFRES (W-RANG:1)
                 COMPUTE W-DROITE = W-RANG - 1
              END-IF
           END-PERFORM
           MULTIPLY W-GAUCHE BY 16 GIVING W-VALEUR
           ADD W-DROITE TO W-VALEUR
           MOVE W-OCTET TO W-ENTREE (W-POSITION:1)
           ADD 1 TO W-POSITION.
      *    CHAQUE REPONSE PART D'UNE VALEUR FAUSSE : UN MODULE QUI NE
      *    REND RIEN SE VOIT.
       3000-APPELER.
           EVALUATE W-MODULE
              WHEN 'SIR'
                 MOVE W-ENTREE TO RSIR-SIREN
                 MOVE 9999 TO RSIR-RC
                 CALL 'SPREFSIR' USING RSIR-PARMS
                 DISPLAY RSIR-RC
              WHEN 'AGE'
                 MOVE W-ENTREE TO RAGE-PARMS
                 MOVE 9999 TO RAGE-RC
                 CALL 'SPREFAGE' USING RAGE-PARMS
                 DISPLAY RAGE-RC
              WHEN 'DEL'
                 MOVE W-ENTREE TO RDEL-PARMS
                 MOVE ALL '?' TO RDEL-RESULTAT
                 MOVE 9999 TO RDEL-RC
                 CALL 'SPREFDEL' USING RDEL-PARMS
                 DISPLAY RDEL-RC ' ' RDEL-RESULTAT '.'
              WHEN 'JUS'
                 MOVE W-ENTREE TO RJUS-ENTREE
                 MOVE 9999 TO RJUS-RC
                 CALL 'SPREFJUS' USING RJUS-PARMS
                 DISPLAY RJUS-RC
              WHEN 'CLE'
                 MOVE W-ENTREE TO RCLE-ENTREE
                 MOVE ALL '?' TO RCLE-CLE
                 MOVE 9999 TO RCLE-RC
                 CALL 'SPREFCLE' USING RCLE-PARMS
                 DISPLAY RCLE-RC ' ' RCLE-CLE '.'
              WHEN 'TYP'
                 MOVE W-ENTREE TO RTYP-ENTREE
                 MOVE 9999 TO RTYP-RC
                 CALL 'SPREFTYP' USING RTYP-PARMS
                 DISPLAY RTYP-RC
              WHEN 'IDE'
                 MOVE W-ENTREE TO RIDE-ENTREE
                 MOVE 9999 TO RIDE-RC
                 CALL 'SPREFIDE' USING RIDE-PARMS
                 DISPLAY RIDE-RC
              WHEN OTHER
                 DISPLAY 'MODULE INCONNU'
                 SET W-FINI TO TRUE
           END-EVALUATE.
