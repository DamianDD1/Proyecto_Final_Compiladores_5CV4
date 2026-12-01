# Compilador de MiniLang

Proyecto final de Compiladores — ESCOM IPN, grupo 5CV4
Equipo: Ríos Chávez Ángel Israel, Delgadillo Díaz Damián
Profesor: Enrique Alfonso Carmona García
Versión 1.0

Compilador de MiniLang a una máquina virtual de pila (MiniVM) que se ejecuta con un
simulador incluido. Fases: léxico, sintáctico (AST), tabla de símbolos, semántico,
código de tres direcciones, optimización y código objetivo.

## Requisitos

- Python 3.10 o superior (sin librerías externas).
- pytest para las pruebas: `pip install pytest`

## Ejecución

```
python minilangc.py examples/factorial.min
```

Opciones:

- `-O0` desactiva la optimización.
- `--emit DIR` guarda en DIR los tokens, el AST, la tabla de símbolos, la IR (antes y
  después de optimizar) y el código objetivo `.vm`.

```
python minilangc.py examples/mayor.min --emit build/mayor
```

Si hay errores se muestran con su código, línea y columna, y el programa termina con
código 2 (3 si el error ocurre en ejecución).

## Pruebas

```
python -m pytest
```

42 pruebas: léxico, sintáctico, semántico, IR/optimización/ejecución y los ejemplos.

## Estructura

```
minilangc.py          comando del compilador
src/minilang/
  lexer/              tokens y analizador léxico
  parser/             analizador sintáctico descendente recursivo
  ast/                nodos del AST, visitor e impresión
  semantic/           tabla de símbolos y análisis semántico
  ir/                 código de tres direcciones
  optimizer/          plegado y propagación de constantes
  backend/            generación de código MiniVM y simulador
  compilador.py       une las fases
tests/                pruebas por fase
examples/             3 programas válidos y 3 con errores
artefactos/           salidas de todas las fases para factorial y mayor
docs/                 especificación, gramática y arquitectura
```
