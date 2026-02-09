#ifndef PROGRAM_H
#define PROGRAM_H

typedef struct prog {
	char* code;
	int size;
	int current;
	int num;
} Program;

Program* initProgram(int size, int num);

void destroyProgram(Program* p);

void appendStringToProgram(Program* p, char* s, int n);

Program* fusionPrograms(Program* p1, Program* p2);

#endif