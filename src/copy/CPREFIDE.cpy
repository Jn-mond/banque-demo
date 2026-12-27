      *----------------------------------------------------------------*
      * CPREFIDE - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFIDE
      * REFERENTIEL - IDENTITE, ADRESSE, TEXTES ET PAYS
      * (REF-RG-02, 03 ET 10)
      *
      * CHAQUE VALEUR ARRIVE ENTIERE, SUR 100 POSITIONS : UNE VALEUR
      * TROP LONGUE EST REFUSEE, JAMAIS COUPEE.
      *----------------------------------------------------------------*
       01  RIDE-PARMS.
           05 RIDE-ENTREE.
              10 RIDE-FONCTION      PIC X(1).
                 88 RIDE-PHYSIQUE           VALUE 'P'.
                 88 RIDE-SOCIETE            VALUE 'S'.
                 88 RIDE-ADRESSE            VALUE 'A'.
                 88 RIDE-UN-TEXTE           VALUE 'T'.
                 88 RIDE-UN-PAYS            VALUE 'C'.
      *       FONCTION P : LA JOURNEE OUVERTE
              10 RIDE-DATE-COMPTABLE
                                    PIC X(8).
      *       FONCTION P. LE SIREN EST FACULTATIF
              10 RIDE-NOM           PIC X(100).
              10 RIDE-PRENOMS       PIC X(100).
              10 RIDE-NAISSANCE     PIC X(100).
              10 RIDE-COMMUNE       PIC X(100).
              10 RIDE-PAYS-NAISSANCE
                                    PIC X(100).
      *       FONCTION S
              10 RIDE-DENOMINATION  PIC X(100).
              10 RIDE-FORME         PIC X(100).
      *       FONCTIONS P ET S
              10 RIDE-SIREN         PIC X(100).
      *       FONCTION A. NUMERO, RUE ET CODE POSTAL SONT FACULTATIFS
              10 RIDE-NUMERO        PIC X(100).
              10 RIDE-RUE           PIC X(100).
              10 RIDE-POSTAL        PIC X(100).
              10 RIDE-VILLE         PIC X(100).
      *       FONCTIONS A ET C
              10 RIDE-PAYS          PIC X(100).
      *       FONCTION T : UN TEXTE OBLIGATOIRE ET SA LONGUEUR ADMISE
              10 RIDE-TEXTE         PIC X(100).
              10 RIDE-MAXI          PIC 9(3).
                 88 RIDE-MAXI-ADMIS         VALUES 1 THRU 70.
      *    PEUT AUSSI RENDRE UN MOTIF DE SPREFSIR : 0302 OU 0303
           05 RIDE-RC               PIC 9(4).
              88 RIDE-OK                    VALUE 0000.
              88 RIDE-APPEL-KO              VALUE 0026.
              88 RIDE-PERSONNE-INCOMPLETE   VALUE 0201.
              88 RIDE-NAISSANCE-KO          VALUE 0202.
              88 RIDE-SOCIETE-INCOMPLETE    VALUE 0301.
              88 RIDE-TROP-LONG             VALUE 1001.
              88 RIDE-CARACTERE-KO          VALUE 1002.
              88 RIDE-ADRESSE-INCOMPLETE    VALUE 1003.
              88 RIDE-PAYS-KO               VALUE 1004.
              88 RIDE-TEXTE-VIDE            VALUE 1005.
