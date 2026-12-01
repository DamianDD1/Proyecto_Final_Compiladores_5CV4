# Especificación de MiniLang

## Tokens

| Categoría | Lexemas |
|---|---|
| Palabras reservadas | `int bool void if else while print func return` |
| Literales | enteros `0 \| [1-9][0-9]*`, booleanos `true false` |
| Identificadores | `[A-Za-z_][A-Za-z0-9_]*` |
| Aritméticos | `+ - * /` |
| Relacionales | `== != < <= > >=` |
| Lógicos | `&& \|\| !` |
| Asignación | `=` |
| Delimitadores | `( ) { } ; ,` |
| Comentarios | `// ...` y `/* ... */` (se ignoran, igual que los espacios) |

Errores léxicos: L01 carácter no reconocido, L02 entero con cero inicial, L03 comentario sin cerrar.

## Tipos

`int` y `bool`. `void` solo como tipo de retorno. No hay conversiones implícitas.
Las variables sin inicializar valen 0 o false.

## Precedencia (de menor a mayor)

| Operadores | Tipos | Asociatividad |
|---|---|---|
| `\|\|` | bool, bool → bool | izquierda |
| `&&` | bool, bool → bool | izquierda |
| `== !=` | mismo tipo → bool | izquierda |
| `< <= > >=` | int, int → bool | izquierda |
| `+ -` | int, int → int | izquierda |
| `* /` | int, int → int | izquierda |
| `- !` unarios | int → int, bool → bool | derecha |

La división es entera y trunca hacia cero. `&&` y `||` evalúan ambos lados.

## Sentencias

```
int x;  bool b = true;          // declaración
x = x + 1;                      // asignación
{ ... }                         // bloque (nuevo ámbito)
if (cond) { ... } else { ... }
while (cond) { ... }
print(expr);
f(a, b);                        // llamada como sentencia
return expr;  return;
```

## Funciones

```
func int suma(int a, int b) { return a + b; }
func void mostrar(int x) { print(x); }
```

Se declaran en el nivel superior y pueden ser recursivas. Las sentencias fuera de
funciones forman el programa principal. Las funciones no ven las variables del
programa principal.
