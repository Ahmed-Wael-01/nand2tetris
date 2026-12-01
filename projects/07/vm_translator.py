import sys
fileName = sys.argv[1]
lines = []
name = fileName.split('\\')[-1]
def push_command(segment, i):
    if segment == 'constant':
        print("""@{num}
    D=A
    @SP
    A=M
    M=D
    @SP
    M=M+1
                """.format(num=i))
        return """@{num}
    D=A
    @SP
    A=M
    M=D
    @SP
    M=M+1
                """.format(num=i)
    elif segment in ['local', 'argument', 'this', 'that']:
        return """@{num}
        D=A
        @{segmentpointer}
        A=D+M
        D=M
        @SP
        A=M
        M=D
        @SP
        M=M+1
        """.format(num=i, segmentpointer=segment_map[segment])
    elif segment == 'static':
        return """@{x}.{num}
    D=M
    @SP
    A=M
    M=D
    @SP
    M=M+1
                """.format(x=name[0:-3], num=i)
    elif segment == 'temp':
        return """@{num}
    D=M
    @SP
    A=M
    M=D
    @SP
    M=M+1
                """.format(num=int(i) + 5)
    elif segment == 'pointer':
        return """@{pointer}
        D=M
        @SP
        A=M
        M=D
        @SP
        M=M+1
""".format(pointer='THIS' if i == '0' else 'THAT')

def pop_command(segment, i):
    if segment in ['local', 'argument', 'this', 'that']:
        return """@{num}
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
""".format(num=i, segmentpointer=segment_map[segment])
    elif segment == 'static':
        return """@{x}.{num}
        D=A
        @SP
        M=M-1
        A=M
        D=M
        @{x}.{num}
        M=D
""".format(x=name[0:-3], num=i)
    elif segment == 'temp':
        return """@{num}
        D=A
        @SP
        M=M-1
        A=M
        D=M
        @{num}
        M=D
                """.format(num=int(i) + 5)
    elif segment == 'pointer':
        return """@SP
        M=M-1
        A=M
        D=M
        @{pointer}
        M=D
""".format(pointer='THIS' if i == '0' else 'THAT')
labelcounter = 0
def add_command():
    return """@SP
    A=M-1
    D=M
    @SP
    M=M-1
    A=M-1
    M=D+M
"""

def sub_command():
    return """@SP
    A=M-1
    D=M
    @SP
    M=M-1
    A=M-1
    M=M-D
"""

def neg_command():
    return """@SP
    A=M-1
    M=-M
    """

def eq_command():
    global labelcounter
    labelcounter += 1
    return """@SP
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
    """.format(labelcount=labelcounter)

def gt_command():
    global labelcounter
    labelcounter += 1
    return """@SP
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
    """.format(labelcount=labelcounter)

def lt_command():
    global labelcounter
    labelcounter += 1
    return """@SP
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
    """.format(labelcount=labelcounter)

def and_command():
    return """@SP
    A=M-1
    D=M
    @SP
    M=M-1
    A=M-1
    M=D&M
    """

def or_command():
    return """@SP
    A=M-1
    D=M
    @SP
    M=M-1
    A=M-1
    M=D|M
    """
def not_command():
    return """@SP
    A=M-1
    M=!M
    """

segment_map = {
    'SP': '0',
    'local': 'LCL',
    'argument': 'ARG',
    'this': 'THIS',
    'that': 'THAT'
}

symbolic_table = {
    'SP': '0',
    'LCL': '1',
    'ARG': '2',
    'THIS': '3',
    'THAT': '4'
}

p_commands = {
    'push': push_command,
    'pop': pop_command
}

a_commands = {
    'add': add_command,
    'sub': sub_command,
    'neg': neg_command,
    'eq': eq_command,
    'gt': gt_command,
    'lt': lt_command,
    'and': and_command,
    'or': or_command,
    'not': not_command
}

try:
    with open(fileName, 'r') as file:
        lines = file.read()
        lines = lines.split('\n')
        lines = list(map(lambda x: x.strip(), lines))
        lines = [x for x in lines if x.isspace() != True and x != '' and x.startswith('//') != True]
except Exception as e:
    print('an error has accured', e)


filtered_lines = []

for line in lines:
    if '//' in line:
        line = line[0:line.index('//')]
    filtered_lines.append(line)

print(filtered_lines)

assembly_code = ""
for line in filtered_lines:
    line = line.split(" ")
    if line[0] in p_commands:
        assembly_code += p_commands[line[0]](line[1], line[2])
    elif line[0] in a_commands:
        assembly_code += a_commands[line[0]]()

filtered_lines = '\n'.join(filtered_lines)

with open(fileName[0:-2] + 'asm', 'w') as file:
    file.write(assembly_code)