       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPSOCISO.
      *----------------------------------------------------------------*
      * SOCLE - DATE DU COBOL (AAAAMMJJ) ET DATE DE DB2 (AAAA-MM-JJ)
      * REGLE  : AUCUNE, SIMPLE CHANGEMENT D'ECRITURE
      * SOURCE : FORMAT ISO DES DATES DE DB2 (OPTION DATETIME ISO)
      *
      * LA DATE N'EST PAS CONTROLEE ICI : DB2 REFUSE UNE DATE FAUSSE.
      *----------------------------------------------------------------*
       DATA DIVISION.
       LINKAGE SECTION.
       COPY CPSOCISO.
       PROCEDURE DIVISION USING SISO-PARMS.
       0000-PRINCIPAL.
           EVALUATE TRUE
              WHEN SISO-ALLONGER
                 MOVE SISO-ANNEE TO SISO-L-ANNEE
                 MOVE SISO-MOIS TO SISO-L-MOIS
                 MOVE SISO-JOUR TO SISO-L-JOUR
                 IF SISO-COURTE = SPACES
                    MOVE SPACES TO SISO-L-TIRET-1
                    MOVE SPACES TO SISO-L-TIRET-2
                 ELSE
                    MOVE '-' TO SISO-L-TIRET-1
                    MOVE '-' TO SISO-L-TIRET-2
                 END-IF
              WHEN SISO-RACCOURCIR
                 MOVE SISO-L-ANNEE TO SISO-ANNEE
                 MOVE SISO-L-MOIS TO SISO-MOIS
                 MOVE SISO-L-JOUR TO SISO-JOUR
              WHEN OTHER
                 MOVE SPACES TO SISO-COURTE
                 MOVE SPACES TO SISO-LONGUE
           END-EVALUATE
           GOBACK.
