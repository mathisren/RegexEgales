%{

#include "regexegales.tab.h"

%}

%%
[a-c] { yylval.ch = yytext[0]; return CHAR; }
"(" { return PAR_O; }
")" { return PAR_F; }
"." { return CONCAT; }
"+" { return UNION; }
"*" { return ETOILE; }
\n { return FDL; }
[ \t] {;}
. { perror("Caractère non reconnu\n"); exit(1); }
%%
