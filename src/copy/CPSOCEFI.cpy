      *----------------------------------------------------------------*
      * CPSOCEFI - FIN COMMUNE DES FICHIERS D'ECHANGE (SOC-RG-15)
      * PARTIE FIXE, POSITIONS 1 A 28. LA SUITE EST EN RESERVE.
      *----------------------------------------------------------------*
       01  SEFI-FIN.
           05 SEFI-TYPE             PIC X(1).
      *    NOMBRE D'ENREGISTREMENTS, SANS L'EN-TETE NI LA FIN
           05 SEFI-NOMBRE           PIC 9(9).
           05 SEFI-TOTAL            PIC S9(15)V9(2)
                                    SIGN IS LEADING SEPARATE CHARACTER.
