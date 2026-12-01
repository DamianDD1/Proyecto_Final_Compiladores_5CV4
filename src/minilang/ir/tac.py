"""Código de tres direcciones (cuádruplos: op, arg1, arg2, res).

    x = a op b        op en + - * / == != < <= > >= && ||
    x = - a / x = ! a (op = neg / not)
    x = a             (op = copy)
    L:                (op = label)
    goto L
    ifFalse a goto L
    param a
    x = call f, n     (o "call f, n" si no se usa el resultado)
    return [a]
    print a           (arg2 = tipo del valor: int o bool)
"""

from dataclasses import dataclass, field

BINARIOS = {"+", "-", "*", "/", "==", "!=", "<", "<=", ">", ">=", "&&", "||"}


def es_constante(x):
    return isinstance(x, (int, bool))


def es_temporal(x):
    return isinstance(x, str) and x.startswith("t") and x[1:].isdigit()


def texto(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    return str(x)


@dataclass
class Quad:
    op: str
    arg1: object = None
    arg2: object = None
    res: object = None

    def usos(self):
        """Nombres que lee la instrucción."""
        if self.op in ("label", "goto", "call"):
            return []
        if self.op in BINARIOS:
            leidos = [self.arg1, self.arg2]
        else:
            leidos = [self.arg1]      # en iffalse, arg2 es la etiqueta
        return [a for a in leidos if isinstance(a, str)]

    def __str__(self):
        a, b, r = texto(self.arg1), texto(self.arg2), self.res
        if self.op in BINARIOS:
            return f"{r} = {a} {self.op} {b}"
        if self.op == "neg":
            return f"{r} = - {a}"
        if self.op == "not":
            return f"{r} = ! {a}"
        if self.op == "copy":
            return f"{r} = {a}"
        if self.op == "label":
            return f"{a}:"
        if self.op == "goto":
            return f"goto {a}"
        if self.op == "iffalse":
            return f"ifFalse {a} goto {b}"
        if self.op == "param":
            return f"param {a}"
        if self.op == "call":
            return f"{r} = call {a}, {b}" if r else f"call {a}, {b}"
        if self.op == "return":
            return "return" if self.arg1 is None else f"return {a}"
        if self.op == "print":
            return f"print {a}"
        return f"{self.op} {a} {b} {r}"


@dataclass
class IRFunc:
    nombre: str
    params: list
    retorna_valor: bool
    codigo: list = field(default_factory=list)

    def nombres(self):
        """Parámetros, variables y temporales en orden de aparición."""
        vistos = list(self.params)
        for q in self.codigo:
            for x in q.usos() + [q.res]:
                if isinstance(x, str) and x not in vistos:
                    vistos.append(x)
        return vistos


@dataclass
class IRProgram:
    funciones: dict

    def texto(self):
        partes = []
        for f in self.funciones.values():
            lineas = [f"func {f.nombre}({', '.join(f.params)}):"]
            for q in f.codigo:
                lineas.append(str(q) if q.op == "label" else "    " + str(q))
            lineas.append("endfunc")
            partes.append("\n".join(lineas))
        return "\n\n".join(partes) + "\n"

    def total(self):
        return sum(len(f.codigo) for f in self.funciones.values())
