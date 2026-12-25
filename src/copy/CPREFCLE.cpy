      *----------------------------------------------------------------*
      * CPREFCLE - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFCLE
      * REFERENTIEL - ECRITURE QUI SERT A COMPARER DEUX IDENTITES
      * (REF-RG-08)
      *----------------------------------------------------------------*
       01  RCLE-PARMS.
      *    VALEURS DEJA ACCEPTEES PAR SPREFIDE
           05 RCLE-ENTREE.
              10 RCLE-NOM           PIC X(70).
              10 RCLE-PRENOMS       PIC X(70).
              10 RCLE-NAISSANCE     PIC X(8).
              10 RCLE-COMMUNE       PIC X(70).
              10 RCLE-PAYS          PIC X(2).
      *    CHAQUE DONNEE A SA PLACE : DEUX IDENTITES DIFFERENTES NE
      *    PEUVENT PAS SE CONFONDRE. UNE LETTRE EN DONNE DEUX AU PLUS.
           05 RCLE-CLE.
              10 RCLE-CLE-NOM       PIC X(140).
              10 RCLE-CLE-PRENOMS   PIC X(140).
              10 RCLE-CLE-NAISSANCE PIC X(8).
              10 RCLE-CLE-COMMUNE   PIC X(140).
              10 RCLE-CLE-PAYS      PIC X(2).
              10 FILLER             PIC X(2).
           05 RCLE-RC               PIC 9(4).
              88 RCLE-OK                    VALUE 0000.
              88 RCLE-APPEL-KO              VALUE 0024.
