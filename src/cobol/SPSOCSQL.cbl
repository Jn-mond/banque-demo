       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPSOCSQL.
      *----------------------------------------------------------------*
      * SOCLE - COMPTE RENDU D'UN ORDRE SQL
      * REGLE  : AUCUNE ERREUR NE PASSE (SPECIFICATION, SECTION 12,
      *          BASE DE DONNEES, POINT 3)
      * SOURCE : CODES SQLCODE ET SQLSTATE DE DB2, COMMUNS A Z/OS ET LUW
      *
      * UN AVERTISSEMENT EST UNE ERREUR : DB2 REND SQLCODE 0 QUAND IL
      * TRONQUE UN TEXTE, ET SEUL SQLSTATE LE DIT (01004).
      *----------------------------------------------------------------*
       DATA DIVISION.
       LINKAGE SECTION.
       COPY CPSOCSQL.
       PROCEDURE DIVISION USING SSQL-RESULTAT.
       0000-PRINCIPAL.
           EVALUATE TRUE
              WHEN SSQL-CODE = 0 AND SSQL-ETAT = '00000'
                 SET SSQL-OK TO TRUE
              WHEN SSQL-CODE = 100
                 SET SSQL-AUCUNE-LIGNE TO TRUE
              WHEN SSQL-CODE = -803
                 SET SSQL-DOUBLON TO TRUE
              WHEN OTHER
                 SET SSQL-KO TO TRUE
           END-EVALUATE
           GOBACK.
