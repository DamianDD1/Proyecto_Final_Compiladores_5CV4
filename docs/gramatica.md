# Gramática de MiniLang

```
programa    → ( funcion | sentencia )* EOF
funcion     → 'func' tipo_ret ID '(' params? ')' bloque
tipo_ret    → 'int' | 'bool' | 'void'
params      → tipo ID ( ',' tipo ID )*
tipo        → 'int' | 'bool'
bloque      → '{' sentencia* '}'
sentencia   → tipo ID ( '=' expr )? ';'
            | ID '=' expr ';'
            | ID '(' args? ')' ';'
            | 'if' '(' expr ')' bloque ( 'else' bloque )?
            | 'while' '(' expr ')' bloque
            | 'print' '(' expr ')' ';'
            | 'return' expr? ';'
            | bloque
args        → expr ( ',' expr )*
expr        → y ( '||' y )*
y           → igualdad ( '&&' igualdad )*
igualdad    → relacional ( ( '==' | '!=' ) relacional )*
relacional  → suma ( ( '<' | '<=' | '>' | '>=' ) suma )*
suma        → termino ( ( '+' | '-' ) termino )*
termino     → unario ( ( '*' | '/' ) unario )*
unario      → ( '-' | '!' ) unario | primario
primario    → INT | BOOL | ID | ID '(' args? ')' | '(' expr ')'
```

## Transformaciones

- La gramática de expresiones original (`E → E + T | T`, etc.) tiene recursión
  izquierda. Se eliminó con `A → Aα | β ⇒ A → βA', A' → αA' | ε`, como en la PE3;
  en el código cada `A'` es un ciclo `while`.
- Las dos sentencias que empiezan con `ID` (asignación y llamada) se distinguen con el
  siguiente token (`=` o `(`).
- `func` antes de una función evita confundirla con una declaración de variable.
- Como las ramas del `if` siempre son bloques, no hay ambigüedad del else colgante.

## Errores sintácticos

S01 se esperaba un token, S02 se esperaba una expresión, S03 sentencia inválida.
Recuperación en modo pánico: se descartan tokens hasta `;`, `}` o el inicio de otra
sentencia y se continúa.
