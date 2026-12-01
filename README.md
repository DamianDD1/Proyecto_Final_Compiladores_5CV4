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

## Ejemplos

Programas válidos (compilan y se ejecutan):

| Programa | Salida esperada |
|---|---|
| `examples/factorial.min` | 1 2 6 24 120 720 true |
| `examples/fibonacci.min` | 0 1 1 2 3 5 8 13 21 34 |
| `examples/mayor.min` | 12 25 true true 100 12 |

Programas con errores (a propósito, para mostrar la detección de errores):

```
python minilangc.py examples/error_lexico.min
python minilangc.py examples/error_sintactico.min
python minilangc.py examples/error_semantico.min
```

| Programa | Errores que debe reportar |
|---|---|
| `error_lexico.min` | L02 cero inicial (`007`), L01 carácter no válido (`@`), L03 comentario sin cerrar |
| `error_sintactico.min` | 5 errores: falta `;`, falta expresión, falta `(` en el if, falta `)` |
| `error_semantico.min` | 8 errores: tipos incompatibles, variable no declarada, redeclaración, condición no booleana, argumentos incorrectos, llamada a algo que no es función |

Ejemplo de mensaje:

```
[E01] error semántico en línea 6, columna 1: variable 'y' no declarada
Compilación fallida: 8 error(es)
```

Códigos de error: léxicos L01–L03, sintácticos S01–S03, semánticos E01–E09
(la lista completa está en `docs/`).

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
