//SOCJ0090 JOB (TRNV,SOC),'SOCLE DATE A FERMER',CLASS=A,MSGCLASS=X,
//             MSGLEVEL=(1,1),NOTIFY=&SYSUID
//*------------------------------------------------------------------
//* SOCLE - DATE DE LA JOURNEE A FERMER, PRISE DANS LE CONTRAT JOURNEE
//*
//* JCL DE REFERENCE, NON EXECUTE : AUCUN Z/OS DISPONIBLE.
//*
//* A PASSER UNE FOIS PAR JOUR, AVANT SOCJ0100 ET JAMAIS APRES. LA DATE
//* EST GARDEE DANS SOCPRM : RELANCER SOCJ0100 NE FERME RIEN DE PLUS
//* (SOC-RG-03). ELLE NE VIENT JAMAIS DE L'HORLOGE.
//*
//* GDG : RECE.SOC.JOURNEE, RECE.SOC.SOCPRM
//*------------------------------------------------------------------
//         SET HLQ=RECE.SOC
//*
//*------------------------------------------------------------------
//* STEP010 : JOURNEE A UNE JOURNEE, ET UNE SEULE. SINON 12.
//*------------------------------------------------------------------
//STEP010  EXEC PGM=ICETOOL
//TOOLMSG  DD SYSOUT=*
//DFSMSG   DD SYSOUT=*
//JOURNEE  DD DISP=SHR,DSN=&HLQ..JOURNEE(0)
//TOOLIN   DD *
  COUNT FROM(JOURNEE) USING(UNIQ) NOTEQUAL(1) RC12
/*
//UNIQCNTL DD *
  INCLUDE COND=(1,1,CH,EQ,C'1')
/*
//*
//*------------------------------------------------------------------
//* STEP020 : DATE EN 1 A 8, PUIS DES ESPACES
//*------------------------------------------------------------------
//STEP020  EXEC PGM=SORT,PARM='ABEND',COND=(4,LT)
//SYSOUT   DD SYSOUT=*
//SORTIN   DD DISP=SHR,DSN=&HLQ..JOURNEE(0)
//SORTOUT  DD DSN=&HLQ..SOCPRM(+1),DISP=(NEW,CATLG,DELETE),
//            SPACE=(TRK,(1,1),RLSE),
//            DCB=(RECFM=FB,LRECL=80,BLKSIZE=0)
//SYSIN    DD *
  OPTION COPY
  INCLUDE COND=(1,1,CH,EQ,C'1')
  OUTREC BUILD=(2,8,72X)
/*
