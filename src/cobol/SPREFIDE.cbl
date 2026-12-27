       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPREFIDE.
      *----------------------------------------------------------------*
      * REFERENTIEL - IDENTITE, ADRESSE, TEXTES ET PAYS
      * REGLES  : REF-RG-02 IDENTITE D'UNE PERSONNE PHYSIQUE
      *           REF-RG-03 IDENTITE D'UNE SOCIETE
      *           REF-RG-10 LONGUEURS ET CARACTERES
      * SOURCES : S1 ET S2 DE LA SPECIFICATION ; DECISIONS DU PROJET
      *
      * LE PREMIER ECART EST RENDU, DANS L'ORDRE DES ZONES. RIEN N'EST
      * MODIFIE. LES CARACTERES SONT CEUX DE L'ISO 8859-15.
      * UNE DONNEE OBLIGATOIRE SANS LETTRE NI CHIFFRE EST ABSENTE.
      *----------------------------------------------------------------*
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SPECIAL-NAMES.
      *    LETTRES EN TROIS SUITES : L'EBCDIC A DES TROUS ENTRE ELLES.
      *    ACCENTS : C0 A FF SAUF LES SIGNES D7 ET F7, PUIS S, Z, OE ET
      *    Y PLACES EN A6, A8, B4, B8 ET BC A BE.
           CLASS LETTRE-MAJUSCULE IS
              'A' THRU 'I' 'J' THRU 'R' 'S' THRU 'Z'
           CLASS LETTRE-OU-CHIFFRE IS
              'A' THRU 'I' 'J' THRU 'R' 'S' THRU 'Z'
              'a' THRU 'i' 'j' THRU 'r' 's' THRU 'z'
              '0' THRU '9'
              X'C0' THRU X'D6' X'D8' THRU X'F6' X'F8' THRU X'FF'
              X'A6' X'A8' X'B4' X'B8' X'BC' THRU X'BE'
      *    EN PLUS : SIGNES COURANTS, EURO (A4) ET DEGRE (B0)
           CLASS CARACTERE-ADMIS IS
              'A' THRU 'I' 'J' THRU 'R' 'S' THRU 'Z'
              'a' THRU 'i' 'j' THRU 'r' 's' THRU 'z'
              '0' THRU '9'
              X'C0' THRU X'D6' X'D8' THRU X'F6' X'F8' THRU X'FF'
              X'A6' X'A8' X'B4' X'B8' X'BC' THRU X'BE'
              X'A4' X'B0'
              ' ' '!' '"' '#' '$' '%' '&' '''' '(' ')' '*' '+' ','
              '-' '.' '/' ':' ';' '=' '?' '@' '_'
      *    UTF-8 : PREMIER OCTET D'UNE SUITE DE DEUX, DE TROIS OU PLUS,
      *    ET OCTETS SUIVANTS
           CLASS UTF-8-DEUX IS X'C2' THRU X'DF'
           CLASS UTF-8-TROIS IS X'E0' THRU X'F4'
           CLASS UTF-8-SUITE IS X'80' THRU X'BF'.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W-MAXI-NOM               PIC 9(3) VALUE 70.
       01  W-MAXI-FORME             PIC 9(3) VALUE 35.
       01  W-MAXI-NUMERO            PIC 9(3) VALUE 16.
       01  W-MAXI-RUE               PIC 9(3) VALUE 70.
       01  W-MAXI-POSTAL            PIC 9(3) VALUE 16.
       01  W-MAXI-VILLE             PIC 9(3) VALUE 35.
       LOCAL-STORAGE SECTION.
       01  L-TEXTE                  PIC X(100).
       01  L-MAXI                   PIC 9(3).
       01  L-POSITION               PIC S9(4) COMP.
       01  L-MOTIF-ABSENT           PIC 9(4).
       01  L-SENS                   PIC X(1).
           88 L-VIDE                         VALUE 'N'.
           88 L-REMPLI                       VALUE 'O'.
       COPY CPSOCDAT.
       COPY CPREFSIR.
       LINKAGE SECTION.
       COPY CPREFIDE.
       PROCEDURE DIVISION USING RIDE-PARMS.
       0000-PRINCIPAL.
           SET RIDE-OK TO TRUE
           EVALUATE TRUE
              WHEN RIDE-PHYSIQUE
                 PERFORM 1000-CONTROLER-PHYSIQUE
              WHEN RIDE-SOCIETE
                 PERFORM 2000-CONTROLER-SOCIETE
              WHEN RIDE-ADRESSE
                 PERFORM 3000-CONTROLER-ADRESSE
              WHEN RIDE-UN-TEXTE
                 PERFORM 4000-CONTROLER-UN-TEXTE
              WHEN RIDE-UN-PAYS
                 MOVE RIDE-PAYS TO L-TEXTE
                 PERFORM 8300-CONTROLER-PAYS
              WHEN OTHER
                 SET RIDE-APPEL-KO TO TRUE
           END-EVALUATE
           GOBACK.

       1000-CONTROLER-PHYSIQUE.
           MOVE RIDE-DATE-COMPTABLE TO SDAT-DATE
           CALL 'SPSOCDAT' USING SDAT-PARMS
           IF SDAT-OK
              PERFORM 1100-CONTROLER-LES-NOMS
              PERFORM 1200-CONTROLER-LA-NAISSANCE
              PERFORM 1300-CONTROLER-LE-LIEU
              IF RIDE-SIREN NOT = SPACES
                 PERFORM 8400-CONTROLER-SIREN
              END-IF
           ELSE
              SET RIDE-APPEL-KO TO TRUE
           END-IF.

       1100-CONTROLER-LES-NOMS.
           SET RIDE-PERSONNE-INCOMPLETE TO TRUE
           MOVE RIDE-RC TO L-MOTIF-ABSENT
           SET RIDE-OK TO TRUE
           MOVE W-MAXI-NOM TO L-MAXI
           MOVE RIDE-NOM TO L-TEXTE
           PERFORM 8000-CONTROLER-OBLIGATOIRE
           MOVE RIDE-PRENOMS TO L-TEXTE
           PERFORM 8000-CONTROLER-OBLIGATOIRE.

       1200-CONTROLER-LA-NAISSANCE.
           IF RIDE-OK
              MOVE RIDE-NAISSANCE (1:8) TO SDAT-DATE
              CALL 'SPSOCDAT' USING SDAT-PARMS
              EVALUATE TRUE
                 WHEN RIDE-NAISSANCE = SPACES
                    SET RIDE-PERSONNE-INCOMPLETE TO TRUE
                 WHEN NOT SDAT-OK
                 WHEN RIDE-NAISSANCE (9:) NOT = SPACES
                 WHEN SDAT-DATE > RIDE-DATE-COMPTABLE
                    SET RIDE-NAISSANCE-KO TO TRUE
                 WHEN OTHER
                    CONTINUE
              END-EVALUATE
           END-IF.

       1300-CONTROLER-LE-LIEU.
           MOVE RIDE-COMMUNE TO L-TEXTE
           PERFORM 8000-CONTROLER-OBLIGATOIRE
           IF RIDE-OK
              MOVE RIDE-PAYS-NAISSANCE TO L-TEXTE
              IF L-TEXTE = SPACES
                 SET RIDE-PERSONNE-INCOMPLETE TO TRUE
              ELSE
                 PERFORM 8300-CONTROLER-PAYS
              END-IF
           END-IF.

       2000-CONTROLER-SOCIETE.
           SET RIDE-SOCIETE-INCOMPLETE TO TRUE
           MOVE RIDE-RC TO L-MOTIF-ABSENT
           SET RIDE-OK TO TRUE
           MOVE W-MAXI-NOM TO L-MAXI
           MOVE RIDE-DENOMINATION TO L-TEXTE
           PERFORM 8000-CONTROLER-OBLIGATOIRE
           MOVE W-MAXI-FORME TO L-MAXI
           MOVE RIDE-FORME TO L-TEXTE
           PERFORM 8000-CONTROLER-OBLIGATOIRE
           IF RIDE-OK AND RIDE-SIREN = SPACES
              SET RIDE-SOCIETE-INCOMPLETE TO TRUE
           END-IF
           PERFORM 8400-CONTROLER-SIREN.

       3000-CONTROLER-ADRESSE.
           SET RIDE-ADRESSE-INCOMPLETE TO TRUE
           MOVE RIDE-RC TO L-MOTIF-ABSENT
           SET RIDE-OK TO TRUE
           MOVE W-MAXI-NUMERO TO L-MAXI
           MOVE RIDE-NUMERO TO L-TEXTE
           PERFORM 8100-CONTROLER-FACULTATIF
           MOVE W-MAXI-RUE TO L-MAXI
           MOVE RIDE-RUE TO L-TEXTE
           PERFORM 8100-CONTROLER-FACULTATIF
           MOVE W-MAXI-POSTAL TO L-MAXI
           MOVE RIDE-POSTAL TO L-TEXTE
           PERFORM 8100-CONTROLER-FACULTATIF
           MOVE W-MAXI-VILLE TO L-MAXI
           MOVE RIDE-VILLE TO L-TEXTE
           PERFORM 8000-CONTROLER-OBLIGATOIRE
           IF RIDE-OK
              MOVE RIDE-PAYS TO L-TEXTE
              IF L-TEXTE = SPACES
                 SET RIDE-ADRESSE-INCOMPLETE TO TRUE
              ELSE
                 PERFORM 8300-CONTROLER-PAYS
              END-IF
           END-IF.

       4000-CONTROLER-UN-TEXTE.
           EVALUATE TRUE
              WHEN RIDE-MAXI IS NOT NUMERIC
              WHEN NOT RIDE-MAXI-ADMIS
                 SET RIDE-APPEL-KO TO TRUE
              WHEN OTHER
                 SET RIDE-TEXTE-VIDE TO TRUE
                 MOVE RIDE-RC TO L-MOTIF-ABSENT
                 SET RIDE-OK TO TRUE
                 MOVE RIDE-MAXI TO L-MAXI
                 MOVE RIDE-TEXTE TO L-TEXTE
                 PERFORM 8000-CONTROLER-OBLIGATOIRE
           END-EVALUATE.

      *    LES PARAGRAPHES 8000 NE FONT RIEN APRES UN PREMIER ECART.
       8000-CONTROLER-OBLIGATOIRE.
           PERFORM 8100-CONTROLER-FACULTATIF
           IF RIDE-OK
              PERFORM 8200-CHERCHER-UN-CONTENU
              IF L-VIDE
                 MOVE L-MOTIF-ABSENT TO RIDE-RC
              END-IF
           END-IF.

       8100-CONTROLER-FACULTATIF.
           IF RIDE-OK AND L-TEXTE NOT = SPACES
              EVALUATE TRUE
                 WHEN L-TEXTE (L-MAXI + 1:) NOT = SPACES
                    SET RIDE-TROP-LONG TO TRUE
                 WHEN L-TEXTE (1:1) = SPACE
                 WHEN L-TEXTE IS NOT CARACTERE-ADMIS
                    SET RIDE-CARACTERE-KO TO TRUE
                 WHEN OTHER
                    PERFORM 8110-CHERCHER-DE-L-UTF-8
                       VARYING L-POSITION FROM 1 BY 1
                       UNTIL L-POSITION > L-MAXI
              END-EVALUATE
           END-IF.

      *    UN TEXTE EN UTF-8 PEUT N'AVOIR QUE DES OCTETS ADMIS : SEULE
      *    LEUR SUITE LE TRAHIT. L-MAXI VAUT 70 AU PLUS : LES DEUX
      *    OCTETS SUIVANTS SONT TOUJOURS DANS L-TEXTE.
       8110-CHERCHER-DE-L-UTF-8.
           IF L-TEXTE (L-POSITION + 1:1) IS UTF-8-SUITE
              IF L-TEXTE (L-POSITION:1) IS UTF-8-DEUX
                 SET RIDE-CARACTERE-KO TO TRUE
              END-IF
              IF L-TEXTE (L-POSITION:1) IS UTF-8-TROIS
                 AND L-TEXTE (L-POSITION + 2:1) IS UTF-8-SUITE
                 SET RIDE-CARACTERE-KO TO TRUE
              END-IF
           END-IF.

       8200-CHERCHER-UN-CONTENU.
           SET L-VIDE TO TRUE
           PERFORM VARYING L-POSITION FROM 1 BY 1
              UNTIL L-POSITION > L-MAXI OR L-REMPLI
              IF L-TEXTE (L-POSITION:1) IS LETTRE-OU-CHIFFRE
                 SET L-REMPLI TO TRUE
              END-IF
           END-PERFORM.

       8300-CONTROLER-PAYS.
           IF L-TEXTE (1:2) IS NOT LETTRE-MAJUSCULE
              OR L-TEXTE (3:) NOT = SPACES
              SET RIDE-PAYS-KO TO TRUE
           END-IF.

      *    LES MOTIFS DE SPREFSIR SONT RENDUS TELS QUELS.
       8400-CONTROLER-SIREN.
           IF RIDE-OK
              MOVE RIDE-SIREN TO RSIR-SIREN
              CALL 'SPREFSIR' USING RSIR-PARMS
              MOVE RSIR-RC TO RIDE-RC
           END-IF.
