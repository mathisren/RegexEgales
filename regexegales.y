%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "program.h"

#if YYBISON
int yylex();
int yyerror();
#endif

// automate actuel 
int compteur = 0;

Program* initProgram(int size, int num) {
	Program* p = (Program*) malloc(sizeof(Program));
    if (p == NULL) {
        fprintf(stderr, "Erreur lors de l'allocation de la mémoire, impossible de continuer");
        exit(1);
    }
	p->code = (char*) malloc(sizeof(char)*size);
	if (p->code == NULL) {
		fprintf(stderr, "Erreur lors de l'allocation de la mémoire, impossible de continuer");
		exit(1);
	}
	p->size = size;
	p->current = 0;
	p->num = num;
	return p;
}

void destroyProgram(Program* p) {
	free(p->code);
	free(p);
}

void appendStringToProgram(Program* p, char* s, int n) {
	if (p->current + n >= p->size) {
		p->size = p->size+n+1;
		char* tmp = realloc(p->code, p->size);
		if (tmp == NULL) {
			fprintf(stderr, "Erreur lors de la réallocation de la mémoire, impossible de continuer");
			destroyProgram(p);
			exit(2);
		}
		p->code = tmp;
	}
	memcpy(p->code+p->current, s, n);
	p->current = p->current + n;
}

Program* fusionPrograms(Program* p1, Program* p2) {
	Program* p3 = initProgram(p1->current + p2->current, compteur);
	compteur++;
	appendStringToProgram(p3, p1->code, p1->current);
	appendStringToProgram(p3, p2->code, p2->current);
	return p3;
}

// pour simplifier l'appel à sprintf
char* automate = "a%d = automate(\"%c\")\n";
char* etoile = "a%d = etoile(a%d)\n";
char* unio = "a%d = union(a%d, a%d)\n";
char* concat = "a%d = concatenation(a%d, a%d)\n";
char* toutfaire = "a%d = tout_faire(a%d)\n";


char* debut = "from automate import *\n\0";
char* fin = "if egal(a%d, a%d):\n\tprint(\"EGAL\")\nelse:\n\tprint(\"NON EGAL\")\n\0";

%}

%code requires { // parce que sinon %union ne connait pas le type Program même si on l'a include avant ?
    #include "program.h"
}

%union {
    Program* prog;
    char ch;
}

%type <prog> regex concat star atom// on définit quel type les règles regex et final doivent contenir
%type <prog> final
%start final //important pour dire que final c le 1er et non ligne (qui est ecrit en premier dans le fichier)
%token <ch> CHAR // on definit quel type CHAR doit contenir 
%token PAR_O PAR_F
%token CONCAT
%token UNION
%left UNION
%left CONCAT
%right ETOILE 
%token FDL

%%

lignes:

    | lignes FDL
;

final:
    regex FDL regex lignes
    {
        $$ = fusionPrograms($1, $3);

        FILE* f = fopen("main.1.py", "wb");
        if (f == NULL) {
            fprintf(stderr, "Impossible d'ouvrir le fichier: %s\n", "main.1.py");
            destroyProgram($1);
            destroyProgram($3);
            destroyProgram($$);
            exit(3);
        }

        fputs(debut, f);
        fwrite($$->code, 1, $$->current, f);
        fprintf(f, toutfaire, compteur-1, $1->num);
        fprintf(f, toutfaire, compteur, $3->num);
        fprintf(f, fin, compteur-1, compteur);
        fclose(f);

        printf("Fin de compilation des regex en Python. Résultat dans le fichier: main.1.py\n");
    }
;

regex:
        regex UNION concat {
            char buffer[128];
            snprintf(buffer, sizeof(buffer), unio, compteur, $1->num, $3->num);
            $$ = fusionPrograms($1, $3);
            appendStringToProgram($$, buffer, strlen(buffer));
            destroyProgram($1);
            destroyProgram($3);
        }
    |   concat {
            $$ = $1;
        }
;
concat:
        concat CONCAT star
        {
            char buffer[128];
            snprintf(buffer, sizeof(buffer), concat, compteur, $1->num, $3->num);
            $$ = fusionPrograms($1, $3);
            appendStringToProgram($$, buffer, strlen(buffer));
            destroyProgram($1);
            destroyProgram($3);
        }

    |   concat star
        {
            char buffer[128];
            snprintf(buffer, sizeof(buffer), concat, compteur, $1->num, $2->num);
            $$ = fusionPrograms($1, $2);
            appendStringToProgram($$, buffer, strlen(buffer));
            destroyProgram($1);
            destroyProgram($2);
        }
    |   star
        {
            $$ = $1;
        }
;

star:
        atom ETOILE {
            Program* tmp = initProgram(128, compteur);
            char buffer[128];
            snprintf(buffer, sizeof(buffer), etoile, compteur, $1->num);
            appendStringToProgram(tmp, buffer, strlen(buffer));
            $$ = fusionPrograms($1, tmp);
            destroyProgram(tmp);
        }
    |   atom {
            $$ = $1;
        }
;


atom:
        CHAR {
            $$ = initProgram(128, compteur);
            char buffer[128];
            snprintf(buffer, sizeof(buffer), automate, compteur, $1);
            appendStringToProgram($$, buffer, strlen(buffer));
            compteur++;
        }
    |   PAR_O regex PAR_F {
            $$ = $2;
        }
;
%%