"""Impresión del AST en forma de árbol de texto y de expresiones en notación prefija."""

from . import nodes as n


def etiqueta(x):
    t = f" : {x.tipo}" if isinstance(x, n.Expr) and x.tipo else ""
    if isinstance(x, n.Program):
        return "Programa"
    if isinstance(x, n.FuncDecl):
        return f"Funcion {x.nombre} -> {x.tipo_ret}"
    if isinstance(x, n.Param):
        return f"Param {x.nombre} : {x.tipo_decl}"
    if isinstance(x, n.Block):
        return "Bloque"
    if isinstance(x, n.VarDecl):
        return f"Declaracion {x.nombre} : {x.tipo_decl}"
    if isinstance(x, n.Assign):
        return f"Asignacion {x.nombre}"
    if isinstance(x, n.IntLit):
        return f"Entero {x.valor}{t}"
    if isinstance(x, n.BoolLit):
        return f"Booleano {str(x.valor).lower()}{t}"
    if isinstance(x, n.Var):
        return f"Var {x.nombre}{t}"
    if isinstance(x, n.Unary):
        return f"Unario {x.op}{t}"
    if isinstance(x, n.Binary):
        return f"Binario {x.op}{t}"
    if isinstance(x, n.Call):
        return f"Llamada {x.nombre}{t}"
    return type(x).__name__


def hijos(x):
    if isinstance(x, n.Program):
        return x.funciones + x.sentencias
    if isinstance(x, n.FuncDecl):
        return x.params + [x.cuerpo]
    if isinstance(x, n.Block):
        return x.sentencias
    if isinstance(x, n.VarDecl):
        return [x.init] if x.init else []
    if isinstance(x, n.Assign):
        return [x.valor]
    if isinstance(x, n.If):
        return [x.cond, x.entonces] + ([x.sino] if x.sino else [])
    if isinstance(x, n.While):
        return [x.cond, x.cuerpo]
    if isinstance(x, (n.Print, n.Return)):
        return [x.valor] if x.valor else []
    if isinstance(x, n.CallStmt):
        return [x.llamada]
    if isinstance(x, n.Unary):
        return [x.operando]
    if isinstance(x, n.Binary):
        return [x.izq, x.der]
    if isinstance(x, n.Call):
        return x.args
    return []


def arbol_texto(raiz):
    lineas = [etiqueta(raiz)]

    def rec(nodo, prefijo):
        hs = hijos(nodo)
        for i, h in enumerate(hs):
            ultimo = i == len(hs) - 1
            lineas.append(prefijo + ("└── " if ultimo else "├── ") + etiqueta(h))
            rec(h, prefijo + ("    " if ultimo else "│   "))

    rec(raiz, "")
    return "\n".join(lineas)


def prefija(e):
    if isinstance(e, n.IntLit):
        return str(e.valor)
    if isinstance(e, n.BoolLit):
        return str(e.valor).lower()
    if isinstance(e, n.Var):
        return e.nombre
    if isinstance(e, n.Unary):
        return f"({e.op} {prefija(e.operando)})"
    if isinstance(e, n.Binary):
        return f"({e.op} {prefija(e.izq)} {prefija(e.der)})"
    if isinstance(e, n.Call):
        return "(" + " ".join([e.nombre] + [prefija(a) for a in e.args]) + ")"
    return "?"
