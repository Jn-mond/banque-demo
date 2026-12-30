       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPREFMAN.
      *----------------------------------------------------------------*
      * REFERENTIEL - DONNER UN MANDAT, LE FINIR, LE LIRE
      * REGLES  : REF-RG-04 ET 06 QUALITE DU MANDATAIRE
      *           REF-RG-17 DONNER UN MANDAT
      *           REF-RG-18 FIN D'UN MANDAT
      * SOURCES : S2, S4 ET S7 DE LA SPECIFICATION ; ACCORD DE TOUS LES
      *           TITULAIRES : DECISION DU PROJET
      *
      * LE TERME EST LE DERNIER JOUR DE POUVOIR. LA FIN ENREGISTREE EST
      * LE PREMIER JOUR SANS POUVOIR. UN TERME DEPASSE TERMINE LE MANDAT
      * MEME SI PGREFSUI N'A PAS ENCORE POSE LA FIN.
      *----------------------------------------------------------------*
       DATA DIVISION.
       LOCAL-STORAGE SECTION.
      *    UNE ZONE DE 100 POSITIONS EST-ELLE UNE DATE REELLE ?
       01  L-ZONE-DATE.
           05 L-JOUR                PIC X(8).
           05 L-RESTE               PIC X(92).
       01  L-LECTURE                PIC X(1).
           88 L-DATE-REELLE                  VALUE 'O'.
           88 L-DATE-FAUSSE                  VALUE 'N'.
       01  L-VIE                    PIC X(1).
           88 L-TERMINE                      VALUE 'T'.
           88 L-NON-TERMINE                  VALUE 'V'.
       COPY CPSOCDAT.
       COPY CPREFQUA.
       LINKAGE SECTION.
       COPY CPREFMAN.
       PROCEDURE DIVISION USING RMAN-PARMS.
       0000-PRINCIPAL.
           SET RMAN-OK TO TRUE
           MOVE SPACE TO RMAN-POUVOIR
           MOVE RMAN-DATE TO SDAT-DATE
           CALL 'SPSOCDAT' USING SDAT-PARMS
           EVALUATE TRUE
              WHEN NOT SDAT-OK
                 SET RMAN-APPEL-KO TO TRUE
              WHEN RMAN-DONNER
                 PERFORM 1000-DONNER-UN-MANDAT
              WHEN RMAN-REVOQUER
              WHEN RMAN-RENONCER
                 PERFORM 2000-FINIR-UN-MANDAT
              WHEN RMAN-LIRE
                 PERFORM 3000-LIRE-LE-POUVOIR
              WHEN OTHER
                 SET RMAN-APPEL-KO TO TRUE
           END-EVALUATE
           GOBACK.

       1000-DONNER-UN-MANDAT.
           PERFORM 8000-CONTROLER-LES-ACCORDS
           EVALUATE TRUE
              WHEN RMAN-APPEL-KO
                 CONTINUE
              WHEN NOT RMAN-DEJA-TITULAIRE AND NOT RMAN-PAS-TITULAIRE
              WHEN NOT RMAN-DEJA-EN-COURS AND NOT RMAN-PAS-EN-COURS
                 SET RMAN-APPEL-KO TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE
           IF RMAN-OK AND RMAN-D-ACCORD < RMAN-TITULAIRES
              SET RMAN-ACCORD-INCOMPLET TO TRUE
           END-IF
           IF RMAN-OK
              PERFORM 1100-CONTROLER-LE-MANDATAIRE
           END-IF
           IF RMAN-OK
              PERFORM 1200-CONTROLER-LE-DEBUT
           END-IF
           IF RMAN-OK AND RMAN-TERME NOT = SPACES
              PERFORM 1300-CONTROLER-LE-TERME
           END-IF.

      *    LES MOTIFS DE SPREFQUA SONT RENDUS TELS QUELS.
       1100-CONTROLER-LE-MANDATAIRE.
           SET RQUA-AGIR TO TRUE
           MOVE RMAN-DATE TO RQUA-DATE
           MOVE RMAN-PERSONNE TO RQUA-PERSONNE
           CALL 'SPREFQUA' USING RQUA-PARMS
           EVALUATE TRUE
              WHEN RQUA-APPEL-KO
                 SET RMAN-APPEL-KO TO TRUE
              WHEN NOT RQUA-OK
                 MOVE RQUA-RC TO RMAN-RC
              WHEN RMAN-DEJA-TITULAIRE
                 SET RMAN-MANDATAIRE-TITULAIRE TO TRUE
              WHEN RMAN-DEJA-EN-COURS
                 SET RMAN-MANDAT-EN-DOUBLE TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

       1200-CONTROLER-LE-DEBUT.
           MOVE RMAN-DEBUT TO L-ZONE-DATE
           PERFORM 9000-LIRE-UNE-DATE
           EVALUATE TRUE
              WHEN L-DATE-FAUSSE
                 SET RMAN-DATE-KO TO TRUE
              WHEN L-JOUR < RMAN-DATE
                 SET RMAN-DEBUT-PASSE TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

       1300-CONTROLER-LE-TERME.
           MOVE RMAN-TERME TO L-ZONE-DATE
           PERFORM 9000-LIRE-UNE-DATE
           EVALUATE TRUE
              WHEN L-DATE-FAUSSE
                 SET RMAN-DATE-KO TO TRUE
              WHEN L-JOUR < RMAN-DEBUT (1:8)
                 SET RMAN-TERME-AVANT-DEBUT TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

      *    UN SEUL TITULAIRE SUFFIT POUR REVOQUER.
       2000-FINIR-UN-MANDAT.
           PERFORM 8000-CONTROLER-LES-ACCORDS
           IF RMAN-RENONCER AND NOT RMAN-PAR-LE-MANDATAIRE
              AND NOT RMAN-SANS-LE-MANDATAIRE
              SET RMAN-APPEL-KO TO TRUE
           END-IF
           IF RMAN-OK
              EVALUATE TRUE
                 WHEN RMAN-REVOQUER AND RMAN-D-ACCORD = 0
                 WHEN RMAN-RENONCER AND RMAN-SANS-LE-MANDATAIRE
                    SET RMAN-PAS-AUTORISE TO TRUE
                 WHEN OTHER
                    PERFORM 4000-LIRE-LE-MANDAT
              END-EVALUATE
           END-IF
           IF RMAN-OK AND L-TERMINE
              SET RMAN-DEJA-TERMINE TO TRUE
           END-IF.

       3000-LIRE-LE-POUVOIR.
           PERFORM 4000-LIRE-LE-MANDAT
           IF RMAN-OK
              IF L-TERMINE OR RMAN-DATE < RMAN-DEBUT (1:8)
                 SET RMAN-INACTIF TO TRUE
              ELSE
                 SET RMAN-ACTIF TO TRUE
              END-IF
           END-IF.

      *    CES DATES VIENNENT DE LA BASE : UNE DATE FAUSSE EST UN DEFAUT
      *    DU PROGRAMME QUI APPELLE.
       4000-LIRE-LE-MANDAT.
           SET L-NON-TERMINE TO TRUE
           IF RMAN-DEBUT = SPACES
              SET RMAN-AUCUN-MANDAT TO TRUE
           ELSE
              MOVE RMAN-DEBUT TO L-ZONE-DATE
              PERFORM 4100-LIRE-UNE-DATE-CONNUE
           END-IF
           IF RMAN-OK AND RMAN-TERME NOT = SPACES
              MOVE RMAN-TERME TO L-ZONE-DATE
              PERFORM 4100-LIRE-UNE-DATE-CONNUE
              IF RMAN-DATE > L-JOUR
                 SET L-TERMINE TO TRUE
              END-IF
           END-IF
           IF RMAN-OK AND RMAN-FIN NOT = SPACES
              MOVE RMAN-FIN TO L-ZONE-DATE
              PERFORM 4100-LIRE-UNE-DATE-CONNUE
              IF RMAN-DATE NOT < L-JOUR
                 SET L-TERMINE TO TRUE
              END-IF
           END-IF.

       4100-LIRE-UNE-DATE-CONNUE.
           PERFORM 9000-LIRE-UNE-DATE
           IF L-DATE-FAUSSE
              SET RMAN-APPEL-KO TO TRUE
           END-IF.

      *    UN MANDATAIRE N'A AUCUN DE CES DROITS : UN ACCORD DONNE PAR
      *    QUELQU'UN D'AUTRE QUE LES PERSONNES ATTENDUES EST REFUSE.
       8000-CONTROLER-LES-ACCORDS.
           EVALUATE TRUE
              WHEN RMAN-TITULAIRES IS NOT NUMERIC
              WHEN NOT RMAN-TITULAIRES-ADMIS
              WHEN RMAN-D-ACCORD IS NOT NUMERIC
              WHEN RMAN-D-ACCORD > RMAN-TITULAIRES
                 SET RMAN-APPEL-KO TO TRUE
              WHEN RMAN-PAR-UN-AUTRE
                 SET RMAN-PAS-AUTORISE TO TRUE
              WHEN RMAN-SANS-AUTRE
                 CONTINUE
              WHEN OTHER
                 SET RMAN-APPEL-KO TO TRUE
           END-EVALUATE.

       9000-LIRE-UNE-DATE.
           MOVE L-JOUR TO SDAT-DATE
           CALL 'SPSOCDAT' USING SDAT-PARMS
           IF SDAT-OK AND L-RESTE = SPACES
              SET L-DATE-REELLE TO TRUE
           ELSE
              SET L-DATE-FAUSSE TO TRUE
           END-IF.
