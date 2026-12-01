"""Simulador de MiniVM.

Instrucciones: PUSH k, LOAD s, STORE s, POP, ADD SUB MUL DIV, EQ NE LT LE GT GE,
AND OR NOT NEG, JMP L, JZ L, CALL f n, RET, RETV, PRINT, PRINTB, HALT.
Los booleanos se representan como 1 (true) y 0 (false).
"""

from ..errors import ErrorEjecucion
from ..ir.ops import operar
from .codegen import OPS

INSTR_A_OP = {v: k for k, v in OPS.items()}
MAX_LLAMADAS = 1000


def ejecutar(vm, salida=None):
    """Devuelve la lista de líneas impresas. Si se pasa `salida`, se llena
    ahí mismo, para conservar lo impreso aunque ocurra un error."""
    salida = [] if salida is None else salida
    pila = []
    marcos = [([], -1)]          # (ranuras, dirección de regreso)
    pc = 0
    while True:
        op, a, b = vm.codigo[pc]
        pc += 1
        ranuras = marcos[-1][0]
        if op == "PUSH":
            pila.append(a)
        elif op == "LOAD":
            pila.append(ranuras[a])
        elif op == "STORE":
            ranuras[a] = pila.pop()
        elif op == "POP":
            pila.pop()
        elif op in ("NEG", "NOT"):
            pila.append(int(operar(INSTR_A_OP[op], pila.pop())))
        elif op in INSTR_A_OP:
            y = pila.pop()
            x = pila.pop()
            pila.append(int(operar(INSTR_A_OP[op], x, y)))
        elif op == "JMP":
            pc = vm.etiquetas[a]
        elif op == "JZ":
            if pila.pop() == 0:
                pc = vm.etiquetas[a]
        elif op == "CALL":
            nparams, nranuras = vm.marcos[a]
            args = [pila.pop() for _ in range(b)][::-1]
            if len(marcos) > MAX_LLAMADAS:
                raise ErrorEjecucion("demasiadas llamadas anidadas (recursión infinita)")
            marcos.append((args + [0] * (nranuras - nparams), pc))
            pc = vm.etiquetas[a]
        elif op == "RET":
            valor = pila.pop()
            pc = marcos.pop()[1]
            pila.append(valor)
        elif op == "RETV":
            pc = marcos.pop()[1]
        elif op == "PRINT":
            salida.append(str(pila.pop()))
        elif op == "PRINTB":
            salida.append("true" if pila.pop() else "false")
        elif op == "HALT":
            return salida
        else:
            raise ErrorEjecucion(f"instrucción desconocida {op}")
