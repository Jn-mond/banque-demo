      *----------------------------------------------------------------*
      * CPREFSIR - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFSIR
      * REFERENTIEL - CLE DE CONTROLE D'UN SIREN (REF-RG-03)
      *----------------------------------------------------------------*
       01  RSIR-PARMS.
      *    LA VALEUR ENTIERE, POUR VOIR CE QUI DEPASSE 9 CHIFFRES
           05 RSIR-SIREN            PIC X(100).
           05 RSIR-RC               PIC 9(4).
              88 RSIR-OK                    VALUE 0000.
              88 RSIR-CLE-KO                VALUE 0302.
              88 RSIR-FORMAT-KO             VALUE 0303.
