       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPSOCSEN.
      *----------------------------------------------------------------*
      * SOCLE - UNE ACTION SENSIBLE EST-ELLE PERMISE ?
      * REGLES  : SOC-RG-01 ET 02 PREMIERE OUVERTURE
      *           SOC-RG-09 LE PASSE DU CALENDRIER NE CHANGE PAS
      *           SOC-RG-11 UNE VALEUR EN VIGUEUR NE CHANGE PLUS
      *           SOC-RG-18 DEUX PERSONNES
      * SOURCES : DECISIONS DU PROJET D-06 ET D-15
      *
      * APPELE A LA DEMANDE, PUIS DE NOUVEAU A LA VALIDATION.
      * LE TYPE ET LES BORNES D'UN PARAMETRE SONT VUS PAR SPSOCTYP.
      * AVANT LA PREMIERE OUVERTURE, TOUTE DATE REELLE EST ADMISE.
      *----------------------------------------------------------------*
       DATA DIVISION.
       LOCAL-STORAGE SECTION.
       01  L-POSITION               PIC S9(4) COMP.
       01  L-CARACTERE              PIC X(1).
       COPY CPSOCDAT.
       LINKAGE SECTION.
       COPY CPSOCSEN.
       PROCEDURE DIVISION USING SSEN-PARMS.
       0000-PRINCIPAL.
           SET SSEN-OK TO TRUE
           PERFORM 1000-CONTROLER-APPEL
           IF SSEN-OK
              IF SSEN-CONTROLER-ACTION
                 PERFORM 2000-CONTROLER-ACTION
              ELSE
                 PERFORM 3000-CONTROLER-DETAIL
              END-IF
           END-IF
           GOBACK.

       1000-CONTROLER-APPEL.
           EVALUATE TRUE
              WHEN NOT SSEN-CONTROLER-ACTION
                 AND NOT SSEN-CONTROLER-DETAIL
                 SET SSEN-APPEL-KO TO TRUE
              WHEN SSEN-BANQUE-OUVERTE
                 MOVE SSEN-DATE-OUVERTE TO SDAT-DATE
                 CALL 'SPSOCDAT' USING SDAT-PARMS
                 IF NOT SDAT-OK
                    SET SSEN-APPEL-KO TO TRUE
                 END-IF
              WHEN NOT SSEN-BANQUE-NEUVE
                 SET SSEN-APPEL-KO TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE
           IF SSEN-OK
              EVALUATE TRUE
                 WHEN SSEN-CALENDRIER
                 WHEN SSEN-PARAMETRE
                 WHEN SSEN-TRAITEMENT
                 WHEN SSEN-OUVERTURE
                    CONTINUE
                 WHEN OTHER
                    SET SSEN-TYPE-KO TO TRUE
              END-EVALUATE
           END-IF.

       2000-CONTROLER-ACTION.
           PERFORM 2100-CONTROLER-AGENT
              VARYING L-POSITION FROM 1 BY 1 UNTIL L-POSITION > 6
           IF SSEN-OK
              EVALUATE TRUE
                 WHEN SSEN-CLE (1:1) = SPACE
                    SET SSEN-CLE-KO TO TRUE
                 WHEN SSEN-DEMANDE
                    CONTINUE
                 WHEN NOT SSEN-VALIDATION
                    SET SSEN-ETAPE-KO TO TRUE
                 WHEN SSEN-DEMANDEUR = SPACES
                    SET SSEN-AGENT-KO TO TRUE
                 WHEN SSEN-DEMANDEUR = SSEN-AGENT
                    SET SSEN-MEME-PERSONNE TO TRUE
                 WHEN OTHER
                    CONTINUE
              END-EVALUATE
           END-IF.

      *    SIX LETTRES MAJUSCULES OU CHIFFRES : AGT001 ET agt001
      *    NE DOIVENT PAS PASSER POUR DEUX PERSONNES.
       2100-CONTROLER-AGENT.
           MOVE SSEN-AGENT (L-POSITION:1) TO L-CARACTERE
           IF L-CARACTERE = SPACE
              OR (L-CARACTERE IS NOT NUMERIC
                  AND L-CARACTERE IS NOT ALPHABETIC-UPPER)
              SET SSEN-AGENT-KO TO TRUE
           END-IF.

       3000-CONTROLER-DETAIL.
           EVALUATE TRUE
              WHEN SSEN-CALENDRIER
                 PERFORM 3100-CONTENU-CALENDRIER
              WHEN SSEN-PARAMETRE
                 PERFORM 3200-CONTENU-PARAMETRE
              WHEN SSEN-TRAITEMENT
                 PERFORM 3300-CONTENU-TRAITEMENT
              WHEN OTHER
                 PERFORM 3400-CONTENU-OUVERTURE
           END-EVALUATE
           IF SSEN-OK
              PERFORM 3500-CONTROLER-DATE
           END-IF.

       3100-CONTENU-CALENDRIER.
           EVALUATE TRUE
              WHEN NOT SSEN-AJOUTER
                 SET SSEN-SENS-KO TO TRUE
              WHEN SSEN-OBJET NOT = SPACES
                 SET SSEN-OBJET-KO TO TRUE
              WHEN NOT SSEN-JOUR-O-OU-N
                 SET SSEN-VALEUR-KO TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

      *    ANNULER UNE VALEUR FUTURE NE PORTE PAS DE VALEUR.
       3200-CONTENU-PARAMETRE.
           EVALUATE TRUE
              WHEN NOT SSEN-AJOUTER AND NOT SSEN-ANNULER
                 SET SSEN-SENS-KO TO TRUE
              WHEN SSEN-OBJET (1:1) = SPACE
                 SET SSEN-OBJET-KO TO TRUE
              WHEN SSEN-AJOUTER AND SSEN-VALEUR (1:1) = SPACE
                 SET SSEN-VALEUR-KO TO TRUE
              WHEN SSEN-ANNULER AND SSEN-VALEUR NOT = SPACES
                 SET SSEN-VALEUR-KO TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

      *    UN NOM DE TRAITEMENT A 8 CARACTERES AU PLUS.
       3300-CONTENU-TRAITEMENT.
           EVALUATE TRUE
              WHEN NOT SSEN-AJOUTER AND NOT SSEN-ANNULER
                 SET SSEN-SENS-KO TO TRUE
              WHEN SSEN-OBJET (1:1) = SPACE
              WHEN SSEN-OBJET (9:8) NOT = SPACES
                 SET SSEN-OBJET-KO TO TRUE
              WHEN SSEN-VALEUR NOT = SPACES
                 SET SSEN-VALEUR-KO TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

       3400-CONTENU-OUVERTURE.
           EVALUATE TRUE
              WHEN SSEN-BANQUE-OUVERTE
                 SET SSEN-DEJA-OUVERTE TO TRUE
              WHEN NOT SSEN-AJOUTER
                 SET SSEN-SENS-KO TO TRUE
              WHEN SSEN-OBJET NOT = SPACES
                 SET SSEN-OBJET-KO TO TRUE
              WHEN SSEN-VALEUR NOT = SPACES
                 SET SSEN-VALEUR-KO TO TRUE
              WHEN NOT SSEN-JOUR-OUVRABLE
                 SET SSEN-JOUR-NON-OUVRABLE TO TRUE
              WHEN OTHER
                 CONTINUE
           END-EVALUATE.

      *    LA DATE SUIT LA JOURNEE OUVERTE. SEULE EXCEPTION : METTRE FIN
      *    A UN TRAITEMENT ATTENDU, POSSIBLE DES LA JOURNEE OUVERTE.
       3500-CONTROLER-DATE.
           MOVE SSEN-DATE TO SDAT-DATE
           CALL 'SPSOCDAT' USING SDAT-PARMS
           EVALUATE TRUE
              WHEN NOT SDAT-OK
                 SET SSEN-DATE-KO TO TRUE
              WHEN SSEN-BANQUE-NEUVE
                 CONTINUE
              WHEN SSEN-DATE > SSEN-DATE-OUVERTE
                 CONTINUE
              WHEN SSEN-DATE = SSEN-DATE-OUVERTE
                 AND SSEN-TRAITEMENT AND SSEN-ANNULER
                 CONTINUE
              WHEN OTHER
                 SET SSEN-DATE-TROP-TOT TO TRUE
           END-EVALUATE.
