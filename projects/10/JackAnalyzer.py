import sys, os

class JackTokenizer:
    symbols = set('{}[]().,;+-*/&|<>=~')
    keyword = {'class', 'constructor', 'function', 'method', 'field', 'static', 'var', 'int', 'char', 'boolean', 'void', 'true', 'false', 'null', 'this', 'let', 'do', 'if', 'else', 'while', 'return'}

    def __init__(self, input_file):
        with open(input_file, 'r', encoding='utf-8') as f:
            self.file = f.read()
        self.length = len(self.file)
        self.cursor = 0
        self.current_token = None

    def hasMoreTokens(self):
        while self.cursor < self.length:
            if self.file[self.cursor].isspace():
                self.cursor += 1
                continue
            
            if self.cursor + 1 < self.length and self.file[self.cursor:self.cursor + 2] == '//':
                self.cursor += 2
                while self.cursor < self.length and self.file[self.cursor] != '\n':
                    self.cursor += 1
                continue
            
            if self.cursor + 1 < self.length and self.file[self.cursor:self.cursor + 2] == '/*':
                self.cursor += 2
                while self.cursor + 1 < self.length and self.file[self.cursor:self.cursor + 2] != '*/':
                    self.cursor += 1
                self.cursor += 2
                continue

            return True

        return False
    
    def advance(self):
        start = self.cursor

        if self.file[self.cursor] in JackTokenizer.symbols:
            self.current_token = self.file[self.cursor]
            self.cursor += 1
        elif self.file[self.cursor] == '"':
            self.cursor += 1
            while self.cursor < self.length and self.file[self.cursor] != '"':
                self.cursor += 1
            self.cursor += 1
            self.current_token = self.file[start:self.cursor]
        else:
            while (self.cursor < self.length and 
                   not self.file[self.cursor].isspace() and 
                   self.file[self.cursor] not in JackTokenizer.symbols and 
                   self.file[self.cursor] != '"'):
                self.cursor += 1
            self.current_token = self.file[start:self.cursor]

    def tokenType(self):
        token = self.current_token
        if token in JackTokenizer.symbols:
            return 'SYMBOL'
        elif token in JackTokenizer.keyword:
            return 'KEYWORD'
        elif token.isdigit():
            return 'INT_CONST'
        elif token[0] == '"':
            return 'STRING_CONST'
        else:
            return 'IDENTIFIER'

    def keyWord(self):
        return self.current_token

    def symbol(self):
        return self.current_token

    def identifier(self):
        return self.current_token

    def intVal(self):
        return self.current_token

    def stringVal(self):
        return self.current_token[1:-1]

class CompilationEngine:
    tag_dict = {
        'SYMBOL': 'symbol',
        'KEYWORD': 'keyword',
        'INT_CONST': 'integerConstant',
        'STRING_CONST': 'stringConstant',
        'IDENTIFIER': 'identifier'
    }

    classVarDec_list = {'field', 'static'}

    subroutines_list = {'constructor', 'function', 'method'}

    escape_dict = {
        '<' : '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        '&': '&amp;'
    }

    op_list = set('+-*/&|<>=')

    def __init__(self, tokenizer, output_file):
        self.tokenizer = tokenizer
        self.output_file = output_file
        self.type_dict = {
            'SYMBOL': tokenizer.symbol,
            'KEYWORD': tokenizer.keyWord,
            'INT_CONST': tokenizer.intVal,
            'STRING_CONST': tokenizer.stringVal,
            'IDENTIFIER': tokenizer.identifier
        }
        self.statements_dict = {
            'let': self.compileLet,
            'if': self.compileIf,
            'while': self.compileWhile,
            'do': self.compileDo,
            'return': self.compileReturn
        }
        if tokenizer.hasMoreTokens():
            self.tokenizer.advance()

    def shiftForward(self):
        t_type = self.tokenizer.tokenType()
        token = self.type_dict[t_type]()
        tag = CompilationEngine.tag_dict[t_type]
        if token in CompilationEngine.escape_dict:
            token = CompilationEngine.escape_dict[token]
        self.output_file.write('<{tag}> {token} </{tag}>\n'.format(tag = tag, token = token))
 
        if self.tokenizer.hasMoreTokens():
            self.tokenizer.advance()

    def compilesSubroutineCall(self):
        if self.tokenizer.symbol() == '.':
            self.shiftForward()
            self.shiftForward()
        self.shiftForward()
        self.compileExpressionList()
        self.shiftForward()

    def compileClass(self):
        self.output_file.write('<class>\n')
        self.shiftForward()
        self.shiftForward()
        self.shiftForward()
        while self.tokenizer.keyWord() in CompilationEngine.classVarDec_list:
            self.compileClassVarDec()
        while self.tokenizer.keyWord() in CompilationEngine.subroutines_list:
            self.compileSubroutine()
        self.shiftForward()
        self.output_file.write('</class>\n')

    def compileClassVarDec(self):
        self.output_file.write('<classVarDec>\n')
        self.shiftForward()
        self.shiftForward()
        self.shiftForward()
        while self.tokenizer.symbol() == ',':
            self.shiftForward()
            self.shiftForward()
        self.shiftForward()
        self.output_file.write('</classVarDec>\n')

    def compileSubroutine(self):
        self.output_file.write('<subroutineDec>\n')
        self.shiftForward()
        self.shiftForward()
        self.shiftForward()
        self.shiftForward()
        self.compileParameterList()
        self.shiftForward()
        self.compileSubroutineBody()
        self.output_file.write('</subroutineDec>\n')

    def compileParameterList(self):
        self.output_file.write('<parameterList>\n')
        if self.tokenizer.symbol() != ')':
            self.shiftForward()
            self.shiftForward()
            while self.tokenizer.symbol() == ',':
                self.shiftForward()
                self.shiftForward()
                self.shiftForward()
        self.output_file.write('</parameterList>\n')

    def compileSubroutineBody(self):
        self.output_file.write('<subroutineBody>\n')
        self.shiftForward()
        while self.tokenizer.keyWord() == 'var':
            self.compileVarDec()
        self.compileStatements()
        self.shiftForward()
        self.output_file.write('</subroutineBody>\n')

    def compileVarDec(self):
        self.output_file.write('<varDec>\n')
        self.shiftForward()
        self.shiftForward()
        self.shiftForward()
        while self.tokenizer.symbol() == ',':
            self.shiftForward()
            self.shiftForward()
        self.shiftForward()
        self.output_file.write('</varDec>\n')

    def compileStatements(self):
        self.output_file.write('<statements>\n')
        while self.tokenizer.keyWord() in self.statements_dict:
            self.statements_dict[self.tokenizer.keyWord()]()
        self.output_file.write('</statements>\n')

    def compileLet(self):
        self.output_file.write('<letStatement>\n')
        self.shiftForward()
        self.shiftForward()
        if self.tokenizer.symbol() == '[':
            self.shiftForward()
            self.compileExpression()
            self.shiftForward()
        self.shiftForward()
        self.compileExpression()
        self.shiftForward()
        self.output_file.write('</letStatement>\n')

    def compileIf(self):
        self.output_file.write('<ifStatement>\n')
        self.shiftForward()
        self.shiftForward()
        self.compileExpression()
        self.shiftForward()
        self.shiftForward()
        self.compileStatements()
        self.shiftForward()
        if self.tokenizer.keyWord() == 'else':
            self.shiftForward()
            self.shiftForward()
            self.compileStatements()
            self.shiftForward()
        self.output_file.write('</ifStatement>\n')

    def compileWhile(self):
        self.output_file.write('<whileStatement>\n')
        self.shiftForward()
        self.shiftForward()
        self.compileExpression()
        self.shiftForward()
        self.shiftForward()
        self.compileStatements()
        self.shiftForward()
        self.output_file.write('</whileStatement>\n')

    def compileDo(self):
        self.output_file.write('<doStatement>\n')
        self.shiftForward()
        self.shiftForward()
        self.compilesSubroutineCall()
        self.shiftForward()
        self.output_file.write('</doStatement>\n')

    def compileReturn(self):
        self.output_file.write('<returnStatement>\n')
        self.shiftForward()
        if self.tokenizer.symbol() != ';':
            self.compileExpression()
        self.shiftForward()
        self.output_file.write('</returnStatement>\n')

    def compileExpression(self):
        self.output_file.write('<expression>\n')
        self.compileTerm()
        while self.tokenizer.symbol() in CompilationEngine.op_list:
            self.shiftForward()
            self.compileTerm()
        self.output_file.write('</expression>\n')

    def compileTerm(self):
        self.output_file.write('<term>\n')
        if self.tokenizer.tokenType() in ['INT_CONST', 'STRING_CONST', 'KEYWORD']:
            self.shiftForward()
        elif self.tokenizer.symbol() == '(':
            self.shiftForward()
            self.compileExpression()
            self.shiftForward()
        elif self.tokenizer.symbol() in ['-', '~']:
            self.shiftForward()
            self.compileTerm()
        else:
            self.shiftForward()
            if self.tokenizer.symbol() == '[':
                self.shiftForward()
                self.compileExpression()
                self.shiftForward()
            elif self.tokenizer.symbol() == '.' or self.tokenizer.symbol() == '(':
                self.compilesSubroutineCall()

        self.output_file.write('</term>\n')

    def compileExpressionList(self):
        self.output_file.write('<expressionList>\n')
        if self.tokenizer.symbol() != ')':
            self.compileExpression()
            while self.tokenizer.symbol() == ',':
                self.shiftForward()
                self.compileExpression()
        self.output_file.write('</expressionList>\n')

if __name__ == '__main__':
    def compileFile(file):
        root, ext = os.path.splitext(file)
        tokenizer = JackTokenizer(file)
        output_file = open(root + '_test.' + 'xml', 'w', encoding="utf-8")
        compileEngine = CompilationEngine(tokenizer, output_file)
        compileEngine.compileClass()
        output_file.close()

    if os.path.isfile(sys.argv[1]):
        compileFile(sys.argv[1])
    elif os.path.isdir(sys.argv[1]):
        entries = os.listdir(sys.argv[1])
        for file in entries:
            root, ext = os.path.splitext(file)
            if ext == '.jack':
                compileFile(os.path.join(sys.argv[1] , file))
    else:
        print('error')