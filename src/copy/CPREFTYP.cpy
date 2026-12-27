      *----------------------------------------------------------------*
      * CPREFTYP - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPREFTYP
      * REFERENTIEL - TYPE DE CLIENT POUR UN COMPTE (REF-RG-09)
      *----------------------------------------------------------------*
       01  RTYP-PARMS.
           05 RTYP-ENTREE.
              10 RTYP-GENRE         PIC X(1).
                 88 RTYP-PHYSIQUE           VALUE 'P'.
                 88 RTYP-SOCIETE            VALUE 'S'.
              10 RTYP-SIREN         PIC X(1).
                 88 RTYP-AVEC-SIREN         VALUE 'O'.
                 88 RTYP-SANS-SIREN         VALUE 'N'.
              10 RTYP-TYPE          PIC X(100).
                 88 RTYP-CONSOMMATEUR       VALUE 'C'.
                 88 RTYP-MICROENTREPRISE    VALUE 'M'.
                 88 RTYP-ENTREPRISE         VALUE 'E'.
      *       ECRITURE DE CPSOCTYP : 9 POUR UN NOMBRE, 2000000.00 POUR
      *       UN MONTANT. A ESPACES SI LE CHIFFRE N'EST PAS DONNE
              10 RTYP-CHIFFRES.
                 15 RTYP-EFFECTIF   PIC X(100).
                 15 RTYP-AFFAIRES   PIC X(100).
                 15 RTYP-BILAN      PIC X(100).
           05 RTYP-RC               PIC 9(4).
              88 RTYP-OK                    VALUE 0000.
              88 RTYP-APPEL-KO              VALUE 0025.
              88 RTYP-TYPE-KO               VALUE 0901.
              88 RTYP-CHIFFRES-ABSENTS      VALUE 0902.
              88 RTYP-TROP-GRANDE           VALUE 0903.
              88 RTYP-CHIFFRE-KO            VALUE 0904.
              88 RTYP-CHIFFRES-DE-TROP      VALUE 0905.
