# Nand2Tetris

Solutions for all 12 projects of **The Elements of Computing Systems** (Nand2Tetris Part I and Part II), from logic gates up to a compiler, operating system, and game on the Hack platform.

## Structure

- `projects/01` - Boolean Logic (`Not`, `And`, `Or`, `Xor`, `Mux`, `DMux`, and 16-bit/multi-way variants)
- `projects/02` - Boolean Arithmetic (`HalfAdder`, `FullAdder`, `Add16`, `Inc16`, `ALU`)
- `projects/03` - Sequential Logic (`Bit`, `Register`, `RAM8` to `RAM16K`, `PC`)
- `projects/04` - Machine Language (`Mult.asm`, `Fill.asm`)
- `projects/05` - Computer Architecture (`Memory.hdl`, `CPU.hdl`, `Computer.hdl`)
- `projects/06` - Hack Assembler (`assembler.py`)
- `projects/07` - VM Translator Part I: Stack Arithmetic and Memory Access (`vm_translator.py`)
- `projects/08` - VM Translator Part II: Program Flow and Function Calls (`vm_translator.py`)
- `projects/09` - High-Level Language: Space shooter game (`Space/`)
- `projects/10` - Compiler Part I: Syntax Analyzer (`JackAnalyzer.py`)
- `projects/11` - Compiler Part II: Code Generator (`JackCompiler.py`)
- `projects/12` - Operating System (`Array`, `Keyboard`, `Math`, `Memory`, `Output`, `Screen`, `String`, `Sys`)

## Requirements

- Python 3 (standard library only)
- Official Nand2Tetris Software Suite (`HardwareSimulator`, `CPUEmulator`, `VMEmulator`) for running `.hdl`, `.asm`, and `.vm` programs

## Usage

### 1. Hack Assembler (`projects/06`)

Translates Hack assembly (`.asm`) into 16-bit Hack machine code (`.hack`) in the same directory:

```bash
python3 projects/06/assembler.py projects/06/pong/Pong.asm
```

Output: `projects/06/pong/Pong.hack`

### 2. VM Translator (`projects/07` and `projects/08`)

Translates VM bytecode (`.vm`) into Hack assembly (`.asm`).

Single `.vm` file (Part I - stack arithmetic and memory segments):

```bash
python3 projects/07/vm_translator.py projects/07/StackArithmetic/StackTest/StackTest.vm
```

Single `.vm` file or multi-file VM directory with `Sys.init` bootstrap (Part II - branching and functions):

```bash
python3 projects/08/vm_translator.py projects/08/FunctionCalls/FibonacciElement
```

### 3. Jack Syntax Analyzer and Compiler (`projects/10` and `projects/11`)

Both tools accept either a single `.jack` file or a directory containing `.jack` files.

Generate parse-tree XML (`<Class>_test.xml`):

```bash
python3 projects/10/JackAnalyzer.py projects/10/Square
```

Compile `.jack` source files into `.vm` bytecode (`<Class>.vm`):

```bash
python3 projects/11/JackCompiler.py projects/11/Pong
```

### 4. Space Game (`projects/09/Space`)

A 2D arcade shooter written in Jack. Precompiled `.vm` files are included in `projects/09/Space`.

To recompile (optional):

```bash
python3 projects/11/JackCompiler.py projects/09/Space
```

To play:

1. Open the Nand2Tetris `VMEmulator`.
2. Load the directory `projects/09/Space`.
3. Set **Animate** to **No animation** and speed to **Fast**.
4. Click **Run** and press any key to start.

Controls:

- `Left Arrow` / `Right Arrow`: Move ship
- `Space`: Fire (up to 3 active bullets)
- `Q`: Quit game
