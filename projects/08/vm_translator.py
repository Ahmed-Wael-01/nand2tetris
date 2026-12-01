import sys, os, glob

segment_map = {
    'SP': '0',
    'local': 'LCL',
    'argument': 'ARG',
    'this': 'THIS',
    'that': 'THAT'
}

commandTypes = {
    'push': 'C_PUSH',
    'pop': 'C_POP',
    'add': 'C_ARITHMETIC',
    'sub': 'C_ARITHMETIC',
    'neg': 'C_ARITHMETIC',
    'eq': 'C_ARITHMETIC',
    'gt': 'C_ARITHMETIC',
    'lt': 'C_ARITHMETIC',
    'and': 'C_ARITHMETIC',
    'or': 'C_ARITHMETIC',
    'not': 'C_ARITHMETIC',
    'label': 'C_LABEL',
    'goto': 'C_GOTO',
    'if-goto': 'C_IF',
    'function': 'C_FUNCTION',
    'call': 'C_CALL',
    'return': 'C_RETURN'
}

class Parser:
    def __init__(self, file):
        self.file = open(file, 'r')

    def hasMoreLines(self):
        cur_pos = self.file.tell()
        does_it = bool(self.file.readline())
        self.file.seek(cur_pos)
        return does_it

    def advance(self):
        self.currLine = self.file.readline().strip()
        while self.currLine == '' or self.currLine[0] == '/':
            self.currLine = self.file.readline().strip()

    def commandType(self):
        return commandTypes[self.currLine.split(' ')[0]]

    def arg1(self):
        if commandTypes[self.currLine.split(' ')[0]] == 'C_ARITHMETIC':
            return self.currLine.split(' ')[0]
        else:
            return self.currLine.split(' ')[1]

    def arg2(self):
        return self.currLine.split(' ')[2]

    def close(self):
        self.file.close()

class CodeWriter:
    def __init__(self, file):
        self.file = open(file.split('.vm')[0] + '.asm', 'w')
        self.labelcounter = 0
        self.file.write("""@256
D=A
@SP
M=D
""")
        self.writeCall('Sys.init', 0)

    def setFileName(self, fileName):
        self.fileName = fileName.split('\\')[-1].split('.vm')[0]

    def writeArithmetic(self, command):
        if command == 'add':
            self.file.write("""@SP
A=M-1
D=M
@SP
M=M-1
A=M-1
M=D+M
""")
        elif command == 'sub':
            self.file.write("""@SP
A=M-1
D=M
@SP
M=M-1
A=M-1
M=M-D
""")
        elif command == 'neg':
            self.file.write("""@SP
A=M-1
M=-M
""")
        elif command == 'eq':
            self.file.write("""@SP
A=M-1
D=M
@SP
M=M-1
A=M-1
D=M-D
@IFEQ{labelcount}
D;JEQ
@SP
A=M-1
M=0
@ENDCOMP{labelcount}
0;JMP
(IFEQ{labelcount})
@SP
A=M-1
M=-1
(ENDCOMP{labelcount})
""".format(labelcount=self.labelcounter))
            self.labelcounter += 1
        elif command == 'gt':
            self.file.write("""@SP
A=M-1
D=M
@SP
M=M-1
A=M-1
D=M-D
@IFGT{labelcount}
D;JGT
@SP
A=M-1
M=0
@ENDCOMP{labelcount}
0;JMP
(IFGT{labelcount})
@SP
A=M-1
M=-1
(ENDCOMP{labelcount})
""".format(labelcount=self.labelcounter))
            self.labelcounter += 1
        elif command == 'lt':
            self.file.write("""@SP
A=M-1
D=M
@SP
M=M-1
A=M-1
D=M-D
@IFLT{labelcount}
D;JLT
@SP
A=M-1
M=0
@ENDCOMP{labelcount}
0;JMP
(IFLT{labelcount})
@SP
A=M-1
M=-1
(ENDCOMP{labelcount})
""".format(labelcount=self.labelcounter))
            self.labelcounter += 1
        elif command == 'and':
            self.file.write("""@SP
A=M-1
D=M
@SP
M=M-1
A=M-1
M=D&M
""")
        elif command == 'or':
            self.file.write("""@SP
A=M-1
D=M
@SP
M=M-1
A=M-1
M=D|M
""")
        elif command == 'not':
            self.file.write("""@SP
A=M-1
M=!M
""")

    def writePushPop(self, command, segment, index):
        if command == 'C_PUSH':
            if segment == 'constant':
                self.file.write("""@{num}
D=A
@SP
A=M
M=D
@SP
M=M+1
""".format(num=index))
            elif segment in ['local', 'argument', 'this', 'that']:
                self.file.write("""@{num}
D=A
@{segmentpointer}
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
""".format(num=index, segmentpointer=segment_map[segment]))
            elif segment == 'static':
                self.file.write("""@{x}.{num}
D=M
@SP
A=M
M=D
@SP
M=M+1
""".format(x=self.fileName, num=index))
            elif segment == 'temp':
                self.file.write("""@{num}
D=M
@SP
A=M
M=D
@SP
M=M+1
""".format(num=int(index) + 5))
            elif segment == 'pointer':
                self.file.write("""@{pointer}
D=M
@SP
A=M
M=D
@SP
M=M+1
""".format(pointer='THIS' if index == '0' else 'THAT'))
        
        elif command == 'C_POP':
            if segment in ['local', 'argument', 'this', 'that']:
                self.file.write("""@{num}
D=A
@{segmentpointer}
A=D+M
D=A
@R13
M=D
@SP
M=M-1
A=M
D=M
@R13
A=M
M=D
""".format(num=index, segmentpointer=segment_map[segment]))
            elif segment == 'static':
                self.file.write("""@{x}.{num}
D=A
@SP
M=M-1
A=M
D=M
@{x}.{num}
M=D
""".format(x=self.fileName, num=index))
            elif segment == 'temp':
                self.file.write("""@{num}
D=A
@SP
M=M-1
A=M
D=M
@{num}
 M=D
""".format(num=int(index) + 5))
            elif segment == 'pointer':
                self.file.write("""@SP
M=M-1
A=M
D=M
@{pointer}
M=D
""".format(pointer='THIS' if index == '0' else 'THAT'))

    def writeLabel(self, label):
        self.file.write("({newlabel})\n".format(newlabel=label))

    def writeGoto(self, label):
        self.file.write("""@{newlabel}
0;JMP
""".format(newlabel=label))

    def writeIf(self, label):
        self.file.write("""@SP
M=M-1
A=M
D=M
@{newlabel}
D;JNE
""".format(newlabel=label))

    def writeFunction(self, functionName, nVars):
        self.writeLabel(functionName)
        for i in range(int(nVars)):
            self.writePushPop('C_PUSH', 'constant', 0)

    def writeCall(self, functionName, nArgs):
        self.writePushPop('C_PUSH', 'constant', '{fName}$ret.{counter}'.format(fName=functionName, counter=self.labelcounter))
        self.file.write("""@LCL
D=M
@SP
A=M
M=D
@SP
M=M+1
@ARG
D=M
@SP
A=M
M=D
@SP
M=M+1
@THIS
D=M
@SP
A=M
M=D
@SP
M=M+1
@THAT
D=M
@SP
A=M
M=D
@SP
M=M+1
""")
        # self.writePushPop('C_PUSH', 'constant', 'LCL')
        # self.writePushPop('C_PUSH', 'constant', 'ARG')
        # self.writePushPop('C_PUSH', 'constant', 'THIS')
        # self.writePushPop('C_PUSH', 'constant', 'THAT')
        self.file.write("""@5
D=A
@SP
D=M-D
@{args}
D=D-A
@ARG
M=D
""".format(args=nArgs))
        self.file.write("""@SP
D=M
@LCL
M=D
""")
        self.writeGoto(functionName)
        self.writeLabel('{fName}$ret.{counter}'.format(fName=functionName, counter=self.labelcounter))
        self.labelcounter += 1

    def writeReturn(self):
        self.file.write("""@LCL
D=M
@R13
M=D
@5
D=A
@R13
A=M-D
D=M
@R14
M=D
@SP
A=M-1
D=M
@ARG
A=M
M=D
@ARG
D=M
@SP
M=D+1
@R13
M=M-1
D=M
A=D
D=M
@THAT
M=D
@R13
M=M-1
D=M
A=D
D=M
@THIS
M=D
@R13
M=M-1
D=M
A=D
D=M
@ARG
M=D
@R13
M=M-1
D=M
A=D
D=M
@LCL
M=D
@R14
A=M
0;JMP
""")

    def close(self):
        self.file.close()

if __name__ == '__main__':
    try:
        path = sys.argv[1]
    except Exception as e:
        print('Please input a file or directory path: ' + e)

    codeWriter = CodeWriter(path)

    if os.path.isdir(path):
        files = glob.glob(path+'\\*.vm')
    else:
        files = [path]

    for file in files:
        codeWriter.setFileName(file)
        parser = Parser(file)
        while parser.hasMoreLines():
            parser.advance()
            command = parser.commandType()
            if command == 'C_PUSH' or command == 'C_POP':
                codeWriter.writePushPop(command, parser.arg1(), parser.arg2())
            elif command == 'C_ARITHMETIC':
                codeWriter.writeArithmetic(parser.arg1())
            elif command == 'C_LABEL':
                codeWriter.writeLabel(parser.arg1())
            elif command == 'C_GOTO':
                codeWriter.writeGoto(parser.arg1())
            elif command == 'C_IF':
                codeWriter.writeIf(parser.arg1())
            elif command == 'C_FUNCTION':
                codeWriter.writeFunction(parser.arg1(), parser.arg2())
            elif command == 'C_CALL':
                codeWriter.writeCall(parser.arg1(), parser.arg2())
            elif command == 'C_RETURN':
                codeWriter.writeReturn()
        parser.close()
    codeWriter.close()
