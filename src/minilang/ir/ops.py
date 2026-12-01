"""Operaciones de MiniLang. Las usan el optimizador (plegado) y la máquina
virtual, así el resultado en compilación y en ejecución es el mismo."""

from ..errors import ErrorEjecucion


def operar(op, a, b=None):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ErrorEjecucion("división entre cero")
        q = abs(a) // abs(b)            # división entera truncada hacia cero (como en C)
        return q if (a >= 0) == (b > 0) else -q
    if op == "==":
        return a == b
    if op == "!=":
        return a != b
    if op == "<":
        return a < b
    if op == "<=":
        return a <= b
    if op == ">":
        return a > b
    if op == ">=":
        return a >= b
    if op == "&&":
        return bool(a) and bool(b)
    if op == "||":
        return bool(a) or bool(b)
    if op == "neg":
        return -a
    if op == "not":
        return not a
    raise ValueError(op)
