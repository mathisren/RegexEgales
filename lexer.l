%{
#include <stdio.h>
#include <stdlib.h>
%}

%%
[a-c]   { printf("TOKEN CHAR(%c) RECONNU\n", yytext[0]); }
"("     { printf("TOKEN ( RECONNU\n"); }
")"     { printf("TOKEN ) RECONNU\n"); }
"."     { printf("TOKEN CONCAT RECONNU\n"); }
"+"     { printf("TOKEN UNION RECONNU\n"); }
"*"     { printf("TOKEN ETOILE RECONNU\n"); }
\n      { printf("TOKEN FDL RECONNU\n"); }
[ \t]   {;}
.       { fprintf(stderr, "ERREUR: Caractère non reconnu '%c'\n", yytext[0]); exit(1); }
%%
