      *----------------------------------------------------------------*
      * CPSOCCLO - PARAMETRES D'APPEL DU SOUS-PROGRAMME SPSOCCLO
      * SOCLE - LA JOURNEE PEUT-ELLE FERMER ?
      * (SOC-RG-01, 02, 03, 05, 08 ET 17)
      *
      * DEUX APPELS : SITUER, AVANT TOUTE RECHERCHE ; PUIS CONCLURE,
      * SEULEMENT SI SITUER REPOND SCLO-OK.
      *----------------------------------------------------------------*
       01  SCLO-PARMS.
           05 SCLO-FONCTION         PIC X(1).
              88 SCLO-SITUER                VALUE 'S'.
              88 SCLO-CONCLURE              VALUE 'C'.
           05 SCLO-DATE-DEMANDEE    PIC X(8).
           05 SCLO-BANQUE           PIC X(1).
              88 SCLO-BANQUE-OUVERTE        VALUE 'O'.
           05 SCLO-DATE-OUVERTE     PIC X(8).
      *    LA DATE DEMANDEE EST-ELLE DEJA PARMI LES JOURNEES FERMEES ?
           05 SCLO-PASSE            PIC X(1).
              88 SCLO-DEJA-PARMI-FERMEES    VALUE 'O'.
      *    CONCLURE : RESULTAT DES RECHERCHES
           05 SCLO-NB-MANQUANTS     PIC S9(9) COMP.
           05 SCLO-DERNIER-ENVOI    PIC X(1).
              88 SCLO-ENVOI-ECRIT           VALUE 'O'.
      *    A ESPACES SI LE CALENDRIER N'A PAS DE JOUR SUIVANT
           05 SCLO-DATE-SUIVANTE    PIC X(8).
           05 SCLO-FIN-CALENDRIER   PIC X(8).
           05 SCLO-JOURS-MINI       PIC S9(9) COMP.
           05 SCLO-RC               PIC 9(2).
              88 SCLO-OK                    VALUE 00.
              88 SCLO-APPEL-KO              VALUE 90.
              88 SCLO-DEJA-FERMEE           VALUE 91.
              88 SCLO-CALENDRIER-COURT      VALUE 92.
              88 SCLO-DATE-KO               VALUE 93.
              88 SCLO-AUCUNE-JOURNEE        VALUE 94.
              88 SCLO-AUTRE-DATE            VALUE 95.
              88 SCLO-TRAITEMENT-MANQUANT   VALUE 96.
              88 SCLO-ENVOI-NON-ECRIT       VALUE 97.
              88 SCLO-SANS-JOUR-SUIVANT     VALUE 98.
      *    CODE RETOUR DU TRAITEMENT : 0, 4 OU 12
           05 SCLO-CODE             PIC 9(2).
              88 SCLO-CODE-NORMAL           VALUE 00.
              88 SCLO-CODE-ALERTE           VALUE 04.
              88 SCLO-CODE-REFUS            VALUE 12.
