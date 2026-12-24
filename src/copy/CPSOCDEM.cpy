      *----------------------------------------------------------------*
      * CPSOCDEM - CONTRAT DEMANDE 1.0 : ACTION SENSIBLE D'UN AGENT
      * SOCLE - ENREGISTREMENTS DE 120 CARACTERES, SANS SEPARATEUR
      * (CONCEPTION, SECTION 8)
      *
      * EN-TETE (CPSOCETE), UNE ACTION, SES DETAILS, FIN (CPSOCEFI).
      * UNE VALIDATION N'A PAS DE DETAIL. LES RESERVES NE SONT PAS
      * CONTROLEES (SOC-RG-16).
      *----------------------------------------------------------------*
       01  SDEM-ENR                 PIC X(120).
       01  SDEM-ACTION.
           05 SDEM-TYPE             PIC X(1).
              88 SDEM-EN-TETE                VALUE '0'.
              88 SDEM-EST-ACTION             VALUE '1'.
              88 SDEM-EST-DETAIL             VALUE '2'.
              88 SDEM-FIN                    VALUE '9'.
           05 SDEM-CONTENU.
              10 SDEM-ETAPE         PIC X(1).
              10 SDEM-GENRE         PIC X(3).
              10 SDEM-AGENT         PIC X(6).
              10 SDEM-CLE           PIC X(35).
              10 SDEM-REFERENCE     PIC X(21).
           05 FILLER                PIC X(53).
       01  SDEM-DETAIL.
           05 FILLER                PIC X(1).
           05 SDEM-LIGNE.
              10 SDEM-SENS          PIC X(1).
              10 SDEM-OBJET         PIC X(16).
              10 SDEM-DATE          PIC X(8).
              10 SDEM-VALEUR        PIC X(50).
           05 FILLER                PIC X(44).
