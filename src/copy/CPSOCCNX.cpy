      *----------------------------------------------------------------*
      * CPSOCCNX - PARAMETRES D'APPEL DU SOUS-PROGRAMME DASOCCNX
      * SOCLE - CONNEXION ET TRANSACTION
      *----------------------------------------------------------------*
       01  SCNX-PARMS.
           05 SCNX-FONCTION         PIC X(1).
              88 SCNX-CONNECTER             VALUE 'C'.
              88 SCNX-VALIDER               VALUE 'V'.
              88 SCNX-ANNULER               VALUE 'A'.
      *       ESSAYER UNE MODIFICATION, PUIS LA DEFAIRE SEULE : LES
      *       VERROUS RESTENT, ET LA TRANSACTION CONTINUE
              88 SCNX-POSER-REPERE          VALUE 'P'.
              88 SCNX-REVENIR-AU-REPERE     VALUE 'R'.
      *       ANNULE D'ABORD CE QUI N'EST PAS VALIDE
              88 SCNX-DECONNECTER           VALUE 'D'.
           05 SCNX-BASE             PIC X(8).
      *    COMPTE A ESPACES : COMPTE DE LA SESSION EN COURS
           05 SCNX-COMPTE           PIC X(8).
      *    EFFACE PAR LE MODULE DES QU'IL A SERVI
           05 SCNX-MOT-DE-PASSE     PIC X(64).
           05 SCNX-VERSION          PIC 9(4).
      *    CONNEXION FAITE PUIS REFUSEE : POURQUOI
           05 SCNX-MOTIF            PIC X(1).
              88 SCNX-AUTRE-BASE            VALUE 'B'.
              88 SCNX-AUTRE-VERSION         VALUE 'V'.
              88 SCNX-CARACTERES-KO         VALUE 'C'.
