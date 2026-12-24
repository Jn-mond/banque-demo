      *----------------------------------------------------------------*
      * CPSOCSQL - COMPTE RENDU D'UN ORDRE SQL, COMMUN A TOUS LES DASOC
      * SOCLE - CALCULE PAR SPSOCSQL A PARTIR DE SQLCODE ET SQLSTATE
      *----------------------------------------------------------------*
       01  SSQL-RESULTAT.
           05 SSQL-RC               PIC 9(2).
              88 SSQL-OK                    VALUE 00.
              88 SSQL-AUCUNE-LIGNE          VALUE 04.
              88 SSQL-DOUBLON               VALUE 08.
              88 SSQL-KO                    VALUE 12.
           05 SSQL-CODE             PIC S9(9)
                                    SIGN IS LEADING SEPARATE CHARACTER.
           05 SSQL-ETAT             PIC X(5).
