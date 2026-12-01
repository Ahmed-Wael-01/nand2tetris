import sys
import re
fileName = sys.argv[1]
lines = []

symbolic_table = {
    'avail': 16,
    'R0': '0',
    'R1': '1',
    'R2': '2',
    'R3': '3',
    'R4': '4',
    'R5': '5',
    'R6': '6',
    'R7': '7',
    'R8': '8',
    'R9': '9',
    'R10': '10',
    'R11': '11',
    'R12': '12',
    'R13': '13',
    'R14': '14',
    'R15': '15',
    'SCREEN': '16384',
    'KBD': '24576',
    'SP': '0',
    'LCL': '1',
    'ARG': '2',
    'THIS': '3',
    'THAT': '4'
}
dest_table = {
    'null': '000',
    'M': '001',
    'D': '010',
    'DM': '011',
    'MD': '011',
    'A': '100',
    'AM': '101',
    'AD': '110',
    'ADM': '111'
}
comp_table = {
    '0': '101010',
    '1': '111111',
    '-1': '111010',
    'D': '001100',
    'A': '110000',
    '!D': '001101',
    '!A': '110001',
    '-D': '001111',
    '-A': '110011',
    'D+1': '011111',
    'A+1': '110111',
    'D-1': '001110',
    'A-1': '110010',
    'D+A': '000010',
    'D-A': '010011',
    'A-D': '000111',
    'D&A': '000000',
    'D|A': '010101'
}
jump_table = {
    'null': '000',
    'JGT': '001',
    'JEQ': '010',
    'JGE': '011',
    'JLT': '100',
    'JNE': '101',
    'JLE': '110',
    'JMP': '111'
}

try:
    with open(fileName, 'r') as file:
        lines = file.read()
        lines = lines.split('\n')
        lines = list(map(lambda x: x.strip(), lines))
        lines = [x for x in lines if x.isspace() != True and x != '' and x.startswith('//') != True]
except Exception as e:
    print('an error has accured', e)

list(map(print, lines))

filtered_lines = []

i = 0
for line in lines:
    if line[0] == '(':
        symbolic_table[line[1:-1]] = str(i)
        continue
    i += 1
for line in lines:
    if '//' in line:
        line = line[0:line.index('//')]
    if line[0] == '@' and line[1].isdigit() == False:
        if line[1:] not in symbolic_table:
            symbolic_table[line[1:]] = symbolic_table['avail']
            symbolic_table['avail'] += 1
        filtered_lines.append('@' + str(symbolic_table[line[1:]]))
    elif line[0] == '(':
        continue
    else:
        filtered_lines.append(line)
    i += 1

print(filtered_lines)
print(symbolic_table)

binary_list = []
for line in filtered_lines:
    print(line)
    if line[0] == '@':
        binary_line = '0'
        binary_line += format(int(line[1:]), 'b')
        binary_line = ('0' * (16 - len(binary_line))) + binary_line
        binary_list.append(binary_line)
    else:
        binary_line = '111'
        line = re.split('=|;', line)

        if len(line) > 2:
            dest = line[0]
            jump = line[2]
            comp = line[1]
        elif line[1][0] == 'J':
            comp = line[0]
            jump = line[1]
            dest = 'null'
        else:
            dest = line[0]
            comp = line[1]
            jump = 'null'

        if 'M' in comp:
            binary_line += '1'
            comp = comp.replace('M', 'A')
        else:
            binary_line += '0'
        binary_line += comp_table[comp]
        binary_line += dest_table[dest]

        binary_line += jump_table[jump]
        binary_list.append(binary_line)
list(map(print, binary_list))
binary_list = '\n'.join(binary_list)

with open(fileName[0:-3] + 'hack', 'w') as file:
    file.write(binary_list)