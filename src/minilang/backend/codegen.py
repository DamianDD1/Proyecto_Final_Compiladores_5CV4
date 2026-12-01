"""Generación de código para MiniVM, una máquina de pila.

Cada variable o temporal de una función ocupa una ranura de su marco
(los parámetros primero). Traducción por plantillas:

    x = a op b        push a; push b; OP; STORE x
    x = a             push a; STORE x
    ifFalse a goto L  push a; JZ L
    goto L            JMP L
    param a           push a
    x = call f, n     CALL f n; STORE x
    return a          push a; RET      (return sin valor: RETV)
    print a           push a; PRINT   (PRINTB si es bool)

donde "push a" es PUSH k si a es constante o LOAD s si es un nombre.
"""

from ..ir.tac import es_constante

OPS = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "==": "EQ", "!=": "NE",
       "<": "LT", "<=": "LE", ">": "GT", ">=": "GE", "&&": "AND", "||": "OR",
       "neg": "NEG", "not": "NOT"}


class ProgramaVM:
    def __init__(self):
        self.codigo = []        # lista de (op, arg1, arg2)
        self.etiquetas = {}     # nombre -> índice
        self.marcos = {}        # función -> (num_params, num_ranuras)
        self.listado = []       # texto para el archivo .vm

    def texto(self):
        return "\n".join(self.listado) + "\n"


def generar_vm(ir):
    vm = ProgramaVM()

    def emit(op, a=None, b=None, comentario=""):
        vm.codigo.append((op, a, b))
        txt = "    " + " ".join(str(x) for x in (op, a, b) if x is not None)
        vm.listado.append(f"{txt:<26}; {comentario}" if comentario else txt)

    def etiqueta(nombre):
        vm.etiquetas[nombre] = len(vm.codigo)
        vm.listado.append(f"{nombre}:")

    emit("CALL", "@main", 0)
    emit("HALT")

    for f in ir.funciones.values():
        nombres = f.nombres()
        ranura = {x: i for i, x in enumerate(nombres)}
        vm.marcos[f.nombre] = (len(f.params), len(nombres))
        vm.listado.append("")
        vm.listado.append(f"; función {f.nombre}: {len(f.params)} parámetro(s), ranuras "
                          + ", ".join(f"{i}={x}" for i, x in enumerate(nombres)))
        etiqueta(f.nombre)

        def push(a):
            if es_constante(a):
                emit("PUSH", int(a))
            else:
                emit("LOAD", ranura[a])

        for q in f.codigo:
            inicio = len(vm.listado)
            if q.op == "label":
                etiqueta(q.arg1)
                continue
            if q.op in ("neg", "not"):
                push(q.arg1)
                emit(OPS[q.op])
                emit("STORE", ranura[q.res])
            elif q.op in OPS:
                push(q.arg1)
                push(q.arg2)
                emit(OPS[q.op])
                emit("STORE", ranura[q.res])
            elif q.op == "copy":
                push(q.arg1)
                emit("STORE", ranura[q.res])
            elif q.op == "goto":
                emit("JMP", q.arg1)
            elif q.op == "iffalse":
                push(q.arg1)
                emit("JZ", q.arg2)
            elif q.op == "param":
                push(q.arg1)
            elif q.op == "call":
                emit("CALL", q.arg1, q.arg2)
                if q.res is not None:
                    emit("STORE", ranura[q.res])
                elif ir.funciones[q.arg1].retorna_valor:
                    emit("POP")
            elif q.op == "return":
                if q.arg1 is None:
                    emit("RETV")
                else:
                    push(q.arg1)
                    emit("RET")
            elif q.op == "print":
                push(q.arg1)
                emit("PRINTB" if q.arg2 == "bool" else "PRINT")
            # comentario con la instrucción TAC de origen
            vm.listado[inicio] = f"{vm.listado[inicio]:<26}; {q}"
    return vm
