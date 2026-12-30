       IDENTIFICATION DIVISION.
       PROGRAM-ID. PGREFAPP.
      *----------------------------------------------------------------*
      * REFERENTIEL - PILOTE DE TEST DES REGLES
      * LIT SUR L'ENTREE STANDARD, 200 POSITIONS AU PLUS :
      *   Dpppppnnhh... RANGE NN OCTETS, ECRITS EN HEXADECIMAL, A LA
      *                 POSITION PPPPP DE LA ZONE D'ENTREE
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
           05 W-POSITION            PIC 9(5).
           05 W-NOMBRE              PIC 9(2).
           05 W-HEXA                PIC X(2) OCCURS 90 TIMES
                                    INDEXED BY IX-HEXA.
           05 FILLER                PIC X(12).
       01  W-APPEL REDEFINES W-LIGNE.
           05 FILLER                PIC X(1).
           05 W-MODULE              PIC X(3).
           05 FILLER                PIC X(196).
       01  W-ENTREE                 PIC X(33400) VALUE SPACES.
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
       COPY CPREFIBA.
       COPY CPREFQUA.
       COPY CPREFOUV.
       COPY CPREFMAN.
       COPY CPREFETA.
       COPY CPREFACT.
       COPY CPREFRUB.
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
              WHEN 'IBA'
                 MOVE W-ENTREE TO RIBA-PARMS
                 MOVE ALL '?' TO RIBA-IBAN
                 MOVE 9999 TO RIBA-RC
                 CALL 'SPREFIBA' USING RIBA-PARMS
                 DISPLAY RIBA-RC ' ' RIBA-IBAN '.'
              WHEN 'QUA'
                 MOVE W-ENTREE TO RQUA-ENTREE
                 MOVE 9999 TO RQUA-RC
                 CALL 'SPREFQUA' USING RQUA-PARMS
                 DISPLAY RQUA-RC
              WHEN 'OUV'
                 MOVE W-ENTREE TO ROUV-ENTREE
                 MOVE 9999 TO ROUV-RC
                 CALL 'SPREFOUV' USING ROUV-PARMS
                 DISPLAY ROUV-RC
              WHEN 'MAN'
                 MOVE W-ENTREE TO RMAN-ENTREE
                 MOVE '?' TO RMAN-POUVOIR
                 MOVE 9999 TO RMAN-RC
                 CALL 'SPREFMAN' USING RMAN-PARMS
                 DISPLAY RMAN-RC ' ' RMAN-POUVOIR '.'
              WHEN 'ETA'
                 PERFORM 3100-APPELER-ETA
              WHEN 'ACT'
                 MOVE W-ENTREE TO RACT-ENTREE
                 MOVE '?' TO RACT-EFFET
                 MOVE 9999 TO RACT-RC
                 CALL 'SPREFACT' USING RACT-PARMS
                 DISPLAY RACT-RC ' ' RACT-EFFET '.'
              WHEN 'RUB'
                 MOVE W-ENTREE TO RRUB-ENTREE
                 MOVE 9999 TO RRUB-RC
                 CALL 'SPREFRUB' USING RRUB-PARMS
                 DISPLAY RRUB-RC
              WHEN OTHER
                 DISPLAY 'MODULE INCONNU'
                 SET W-FINI TO TRUE
           END-EVALUATE.
       3100-APPELER-ETA.
           MOVE W-ENTREE TO RETA-ENTREE
           MOVE ALL '?' TO RETA-SORTIE
           MOVE 9 TO RETA-NB-MOTIFS
           PERFORM VARYING W-RANG FROM 1 BY 1 UNTIL W-RANG > 5
              MOVE 9999 TO RETA-MOTIF (W-RANG)
           END-PERFORM
           MOVE 9999 TO RETA-RC
           CALL 'SPREFETA' USING RETA-PARMS
           DISPLAY RETA-RC ' ' RETA-SORTIE ' ' RETA-NB-MOTIFS ' '
              RETA-MOTIF (1) RETA-MOTIF (2) RETA-MOTIF (3)
              RETA-MOTIF (4) RETA-MOTIF (5).
