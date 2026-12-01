import sys, os

class SymbolTable:
    def __init__(self):
        self.classTable = {}
        self.subroutineTable = {}
        self.counts = {
            'STATIC': 0,
            'FIELD': 0,
            'ARG': 0,
            'VAR': 0
        }

    def reset(self):
        self.subroutineTable.clear()
        self.counts['ARG'] = 0
        self.counts['VAR'] = 0

    def define(self, name, type, kind):
        if kind == 'STATIC' or kind == 'FIELD':
            self.classTable[name] = {'type': type, 'kind': kind, 'index': self.counts[kind]}
            self.counts[kind] = self.counts[kind] + 1
        elif kind == 'ARG' or kind == 'VAR':
            self.subroutineTable[name] = {'type': type, 'kind': kind, 'index': self.counts[kind]}
            self.counts[kind] = self.counts[kind] + 1

    def varCount(self, kind):
        return self.counts[kind]
    
    def kindOf(self, name):
        if name in self.subroutineTable:
            return self.subroutineTable[name]['kind']
        if name in self.classTable:
            return self.classTable[name]['kind']
        return 'NONE'

    def typeOf(self, name):
        if name in self.subroutineTable:
            return self.subroutineTable[name]['type']
        if name in self.classTable:
            return self.classTable[name]['type']
        return 'NONE'

    def indexOf(self, name):
        if name in self.subroutineTable:
            return self.subroutineTable[name]['index']
        if name in self.classTable:
            return self.classTable[name]['index']
        return -1

class VMWriter:
    def __init__(self, output_file):
        self.output_file = output_file

    def writePush(self, segment, index):
        self.output_file.write('push {seg} {idx}\n'.format(seg=segment, idx=index))

    def writePop(self, segment, index):
        self.output_file.write('pop {seg} {idx}\n'.format(seg=segment, idx=index))

    def writeArithmetic(self, command):
        self.output_file.write(command + '\n')

    def writeLabel(self, label):
        self.output_file.write('label {}\n'.format(label))

    def writeGoto(self, label):
        self.output_file.write('goto {}\n'.format(label))

    def writeIf(self, label):
        self.output_file.write('if-goto {}\n'.format(label))

    def writeCall(self, name, nArgs):
        self.output_file.write('call {name} {nArgs}\n'.format(name=name, nArgs=nArgs))

    def writeFunction(self, name, nVars):
        self.output_file.write('function {name} {nVars}\n'.format(name=name, nVars=nVars))

    def writeReturn(self):
        self.output_file.write('return\n')

    def close(self):
        self.output_file.close()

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
    seg_dict = {
        'STATIC': 'static',
        'FIELD': 'this',
        'ARG': 'argument',
        'VAR': 'local'
    }
   
    op_dict = {
        '+': 'add',
        '-': 'sub',
        '&': 'and',
        '|': 'or',
        '<': 'lt',
        '>': 'gt',
        '=': 'eq'
    }

    op_list = set('+-*/&|<>=')

    classVarDec_list = {'field', 'static'}

    subroutines_list = {'constructor', 'function', 'method'}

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
        self.VMWriter = VMWriter(output_file)
        self.SymbolTable = SymbolTable()
        if tokenizer.hasMoreTokens():
            self.tokenizer.advance()

    def shiftForward(self):
        t_type = self.tokenizer.tokenType()
        token = self.type_dict[t_type]()
        if self.tokenizer.hasMoreTokens():
            self.tokenizer.advance()
        
        return token

    def compilesSubroutineCall(self, token):
        count = 0
        if self.tokenizer.symbol() == '.':
            if self.SymbolTable.kindOf(token) != 'NONE':
                self.VMWriter.writePush(CompilationEngine.seg_dict[self.SymbolTable.kindOf(token)], self.SymbolTable.indexOf(token))
                token = self.SymbolTable.typeOf(token)
                count = count + 1
            token = token + self.shiftForward()
            token = token + self.shiftForward()
        else:
            self.VMWriter.writePush('pointer', 0)
            token = self.className + '.' + token
            count = count + 1
        self.shiftForward()
        
        count = count + self.compileExpressionList()
        self.VMWriter.writeCall(token, count)
        self.shiftForward()

    def compileClass(self):
        self.shiftForward()
        self.className = self.shiftForward()
        self.shiftForward()
        while self.tokenizer.keyWord() in CompilationEngine.classVarDec_list:
            self.compileClassVarDec()
        while self.tokenizer.keyWord() in CompilationEngine.subroutines_list:
            self.compileSubroutine()
        self.shiftForward()
        self.VMWriter.close()

    def compileClassVarDec(self):
        kind = self.shiftForward()
        type = self.shiftForward()
        name = self.shiftForward()
        self.SymbolTable.define(name, type, 'STATIC' if kind == 'static' else 'FIELD')
        while self.tokenizer.symbol() == ',':
            self.shiftForward()
            name = self.shiftForward()
            self.SymbolTable.define(name, type, 'STATIC' if kind == 'static' else 'FIELD')
        self.shiftForward()

    def compileSubroutine(self):
        self.SymbolTable.reset()
        self.labelCounter = 0
        subType = self.shiftForward()
        if subType == 'method':
            self.SymbolTable.define('this', self.className, 'ARG')
        self.shiftForward()
        self.subName = self.shiftForward()
        self.shiftForward()
        self.compileParameterList()
        self.shiftForward()
        self.compileSubroutineBody(subType)

    def compileParameterList(self):
        if self.tokenizer.symbol() != ')':
            type = self.shiftForward()
            name = self.shiftForward()
            self.SymbolTable.define(name, type, 'ARG')
            while self.tokenizer.symbol() == ',':
                self.shiftForward()
                type = self.shiftForward()
                name = self.shiftForward()
                self.SymbolTable.define(name, type, 'ARG')

    def compileSubroutineBody(self, subType):
        self.shiftForward()
        while self.tokenizer.keyWord() == 'var':
            self.compileVarDec()
        self.VMWriter.writeFunction(self.className + '.' + self.subName, self.SymbolTable.varCount('VAR'))
        if subType == 'method':
            self.VMWriter.writePush('argument', 0)
            self.VMWriter.writePop('pointer', 0)
        elif subType == 'constructor':
            self.VMWriter.writePush('constant', self.SymbolTable.varCount('FIELD'))
            self.VMWriter.writeCall('Memory.alloc', 1)
            self.VMWriter.writePop('pointer', 0)
        self.compileStatements()
        self.shiftForward()

    def compileVarDec(self):
        self.shiftForward()
        type = self.shiftForward()
        name = self.shiftForward()
        self.SymbolTable.define(name, type, 'VAR')
        while self.tokenizer.symbol() == ',':
            self.shiftForward()
            name = self.shiftForward()
            self.SymbolTable.define(name, type, 'VAR')
        self.shiftForward()

    def compileStatements(self):
        while self.tokenizer.keyWord() in self.statements_dict:
            self.statements_dict[self.tokenizer.keyWord()]()

    def compileLet(self):
        self.shiftForward()
        token = self.shiftForward()
        kind = self.SymbolTable.kindOf(token)
        index = self.SymbolTable.indexOf(token)
        if self.tokenizer.symbol() == '[':
            self.shiftForward()
            self.VMWriter.writePush(CompilationEngine.seg_dict[kind], index)
            self.compileExpression()
            self.VMWriter.writeArithmetic('add')
            self.shiftForward()
            self.shiftForward()
            self.compileExpression()
            self.shiftForward()
            self.VMWriter.writePop('temp', 0)
            self.VMWriter.writePop('pointer', 1)
            self.VMWriter.writePush('temp', 0)
            self.VMWriter.writePop('that', 0)
        else:
            self.shiftForward()
            self.compileExpression()
            self.VMWriter.writePop(CompilationEngine.seg_dict[kind], index)
            self.shiftForward()

    def compileIf(self):
        self.labelCounter = self.labelCounter + 1
        first = self.labelCounter
        self.labelCounter = self.labelCounter + 1
        second = self.labelCounter
        self.shiftForward()
        self.shiftForward()
        self.compileExpression()
        self.shiftForward()
        self.VMWriter.writeArithmetic('not')
        self.VMWriter.writeIf('L' + str(first))
        self.shiftForward()
        self.compileStatements()
        self.shiftForward()
        if self.tokenizer.keyWord() == 'else':
            self.VMWriter.writeGoto('L'+ str(second))
            self.VMWriter.writeLabel('L'+ str(first))
            self.shiftForward()
            self.shiftForward()
            self.compileStatements()
            self.shiftForward()
            self.VMWriter.writeLabel('L'+ str(second))
        else:
            self.VMWriter.writeLabel('L'+ str(first))

    def compileWhile(self):
        self.labelCounter = self.labelCounter + 1
        first = self.labelCounter
        self.labelCounter = self.labelCounter + 1
        second = self.labelCounter
        self.shiftForward()
        self.shiftForward()
        self.VMWriter.writeLabel('L'+str(first))
        self.compileExpression()
        self.VMWriter.writeArithmetic('not')
        self.VMWriter.writeIf('L'+str(second))
        self.shiftForward()
        self.shiftForward()
        self.compileStatements()
        self.VMWriter.writeGoto('L'+str(first))
        self.VMWriter.writeLabel('L'+str(second))
        self.shiftForward()

    def compileDo(self):
        self.shiftForward()
        tkn = self.shiftForward()
        self.compilesSubroutineCall(tkn)
        self.shiftForward()
        self.VMWriter.writePop('temp', 0)

    def compileReturn(self):
        self.shiftForward()
        if self.tokenizer.symbol() != ';':
            self.compileExpression()
        else:
            self.VMWriter.writePush('constant', 0)
        self.VMWriter.writeReturn()
        self.shiftForward()

    def compileExpression(self):
        self.compileTerm()
        while self.tokenizer.symbol() in CompilationEngine.op_list:
            op = self.shiftForward()
            self.compileTerm()
            if op == '*':
                self.VMWriter.writeCall('Math.multiply', 2)
            elif op == '/':
                self.VMWriter.writeCall('Math.divide', 2)
            else:
                self.VMWriter.writeArithmetic(CompilationEngine.op_dict[op])

    def compileTerm(self):
        kind = self.tokenizer.tokenType()
        if self.tokenizer.tokenType() in ['INT_CONST', 'STRING_CONST', 'KEYWORD']:
            tkn = self.shiftForward()
            if kind == 'INT_CONST':
                self.VMWriter.writePush('constant', tkn)
            elif kind == 'STRING_CONST':
                self.VMWriter.writePush('constant', len(tkn))
                self.VMWriter.writeCall('String.new', 1)
                for i in tkn:
                    self.VMWriter.writePush('constant', ord(i))
                    self.VMWriter.writeCall('String.appendChar', 2)
            if kind == 'KEYWORD' and tkn in ['false', 'null', 'true', 'this']:
                if tkn == 'false' or tkn == 'null':
                    self.VMWriter.writePush('constant', 0)
                elif tkn == 'true':
                    self.VMWriter.writePush('constant', 1)
                    self.VMWriter.writeArithmetic('neg')
                else:
                    self.VMWriter.writePush('pointer', 0)

        elif self.tokenizer.symbol() == '(':
            self.shiftForward()
            self.compileExpression()
            self.shiftForward()
        elif self.tokenizer.symbol() in ['-', '~']:
            op = self.tokenizer.symbol()
            self.shiftForward()
            self.compileTerm()
            if op == '-':
                self.VMWriter.writeArithmetic('neg')
            else:
                self.VMWriter.writeArithmetic('not')
        else:
            tkn = self.shiftForward()
            if self.tokenizer.symbol() == '[':
                kind = self.SymbolTable.kindOf(tkn)
                index = self.SymbolTable.indexOf(tkn)
                self.VMWriter.writePush(CompilationEngine.seg_dict[kind], index)
                self.shiftForward()
                self.compileExpression()
                self.VMWriter.writeArithmetic('add')
                self.VMWriter.writePop('pointer', 1)
                self.VMWriter.writePush('that', 0)
                self.shiftForward()
            elif self.tokenizer.symbol() == '.' or self.tokenizer.symbol() == '(':
                self.compilesSubroutineCall(tkn)
            else:
                kind = self.SymbolTable.kindOf(tkn)
                index = self.SymbolTable.indexOf(tkn)
                self.VMWriter.writePush(CompilationEngine.seg_dict[kind], index)


    def compileExpressionList(self):
        expCount = 0
        if self.tokenizer.symbol() != ')':
            expCount = expCount + 1
            self.compileExpression()
            while self.tokenizer.symbol() == ',':
                expCount = expCount + 1
                self.shiftForward()
                self.compileExpression()
        return expCount

if __name__ == '__main__':
    def compileFile(file):
        root, ext = os.path.splitext(file)
        tokenizer = JackTokenizer(file)
        output_file = open(root + '.vm', 'w', encoding="utf-8")
        compileEngine = CompilationEngine(tokenizer, output_file)
        compileEngine.compileClass()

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