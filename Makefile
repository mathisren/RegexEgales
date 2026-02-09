LDFLAGS="-L/usr/local/opt/flex/lib"

TARGET = regexegales

YACC_SRC = $(TARGET).y
LEX_SRC  = $(TARGET).l

YACC_C   = $(TARGET).tab.c
YACC_H   = $(TARGET).tab.h
LEX_C    = $(TARGET).yy.c

ZIPFOLDER="RENOU_COSSEC"

all: $(TARGET)

$(TARGET): $(YACC_C) $(LEX_C)
	$(CC) $(CFLAGS) -o $@ $^ ${LDFLAGS} -ly -lfl

$(YACC_C) $(YACC_H): $(YACC_SRC)
	bison -d -v $^

$(LEX_C): $(LEX_SRC)
	flex -o $@ $^

clean:
	rm -f $(TARGET) $(TARGET).output $(TARGET).vcg
	rm -f $(YACC_C) $(YACC_H)
	rm -f $(LEX_C) 
	rm -f main.1.py
	rm -f lexer lex.yy.c
	rm -rf ${ZIPFOLDER}
	rm -rf __pycache__/

run: $(TARGET)
	cat test.1 | ./$(TARGET)
	python3 main.1.py

test: 
	flex lexer.l
	$(CC) $(CFLAGS) lex.yy.c -o lexer -lfl
	cat test.1 | ./lexer

	python3 tests.py


zip:
	rm -rf ${ZIPFOLDER}
	rm -f ${ZIPFOLDER}.zip

	mkdir ${ZIPFOLDER}
	cp $(LEX_SRC) $(YACC_SRC) Makefile program.h tokens.h tests.py test.1 automate.py lexer.l ${ZIPFOLDER}
	zip -r ${ZIPFOLDER}.zip ${ZIPFOLDER}