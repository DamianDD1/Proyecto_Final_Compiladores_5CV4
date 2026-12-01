# Arquitectura

```
fuente → Lexer → tokens → Parser → AST → Semántico → AST anotado + tabla
       → Generador IR → TAC → Optimizador → TAC → Generador MiniVM → .vm → Simulador
```

| Fase | Archivo | Salida |
|---|---|---|
| Léxico | lexer/lexer.py | lista de tokens |
| Sintáctico | parser/parser.py | AST |
| Semántico | semantic/analyzer.py | AST con tipos, tabla de símbolos |
| IR | ir/generator.py | código de tres direcciones |
| Optimización | optimizer/optimizer.py | IR optimizada |
| Código objetivo | backend/codegen.py | programa MiniVM |
| Ejecución | backend/vm.py | salida del programa |

Si el léxico o el sintáctico tienen errores no se hace el semántico; si el semántico
tiene errores no se genera código.

## Errores semánticos

E01 variable no declarada, E02 redeclaración, E03 tipo incorrecto en asignación,
E04 tipos incorrectos en operador, E05 condición no booleana, E06 no es función,
E07 argumentos incorrectos, E08 return incorrecto, E09 falta return.

## IR (cuádruplos)

`x = a op b`, `x = -a`, `x = !a`, `x = a`, `L:`, `goto L`, `ifFalse a goto L`,
`param a`, `x = call f, n`, `return a`, `print a`.

## Optimización

Propagación y plegado de constantes dentro de cada bloque básico y eliminación de
temporales sin uso. Es correcta porque dentro de un bloque básico no hay saltos de
entrada ni de salida intermedios, al llegar a una etiqueta se olvidan las constantes,
las llamadas no pueden modificar variables del llamador y el plegado usa la misma
función que el simulador. Las divisiones entre cero no se pliegan.

## MiniVM

Máquina de pila. Cada función tiene un marco con una ranura por parámetro, variable y
temporal. Instrucciones: `PUSH k`, `LOAD s`, `STORE s`, `POP`, `ADD SUB MUL DIV`,
`EQ NE LT LE GT GE`, `AND OR NOT NEG`, `JMP L`, `JZ L`, `CALL f n`, `RET`, `RETV`,
`PRINT`, `PRINTB`, `HALT`.
