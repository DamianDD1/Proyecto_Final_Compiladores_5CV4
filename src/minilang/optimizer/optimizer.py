"""Optimización local: propagación y plegado de constantes por bloque básico,
y eliminación de temporales que quedaron sin usar.

Correctitud:
- Un bloque básico solo se entra por su primera instrucción y se sale por
  la última. Si dentro del bloque se hizo x = c y x no cambia antes de un
  uso, ese uso siempre ve c. Al llegar a una etiqueta o después de un salto
  se olvidan todas las constantes, así que nada se propaga entre bloques.
- Una llamada no puede cambiar variables del llamador (no hay globales y
  los parámetros son por valor), por eso no invalida las constantes.
- El plegado usa la misma función operar() que la máquina virtual.
- No se pliega una división entre cero ni se borra una división sin usar,
  porque el error en ejecución debe seguir ocurriendo.
"""

from ..errors import ErrorEjecucion
from ..ir.ops import operar
from ..ir.tac import BINARIOS, Quad, es_constante, es_temporal


def plegar_bloques(f, stats):
    consts = {}
    nuevo = []
    for q in f.codigo:
        q = Quad(q.op, q.arg1, q.arg2, q.res)
        if q.op == "label":
            consts = {}
            nuevo.append(q)
            continue

        # 1. propagación: se reemplazan variables con valor constante conocido
        if isinstance(q.arg1, str) and q.arg1 in consts and q.op not in ("goto", "call"):
            q.arg1 = consts[q.arg1]
            stats["propagación de constantes"] += 1
        if q.op in BINARIOS and isinstance(q.arg2, str) and q.arg2 in consts:
            q.arg2 = consts[q.arg2]
            stats["propagación de constantes"] += 1

        # 2. plegado: operación con operandos constantes -> copia de constante
        if (q.op in BINARIOS and es_constante(q.arg1) and es_constante(q.arg2)) or \
                (q.op in ("neg", "not") and es_constante(q.arg1)):
            try:
                valor = operar(q.op, q.arg1, q.arg2)
                q = Quad("copy", valor, None, q.res)
                stats["plegado de constantes"] += 1
            except ErrorEjecucion:
                pass

        nuevo.append(q)

        if q.res is not None:
            if q.op == "copy" and es_constante(q.arg1):
                consts[q.res] = q.arg1
            else:
                consts.pop(q.res, None)
        if q.op in ("goto", "iffalse", "return"):
            consts = {}
    f.codigo = nuevo


def eliminar_temporales(f, stats):
    usos = {}
    for q in f.codigo:
        for u in q.usos():
            usos[u] = usos.get(u, 0) + 1
    nuevo = []
    for q in f.codigo:
        sin_uso = es_temporal(q.res) and usos.get(q.res, 0) == 0
        if sin_uso and q.op == "call":
            q = Quad("call", q.arg1, q.arg2, None)      # la llamada se conserva
        elif sin_uso and q.op != "/":
            stats["temporales eliminados"] += 1
            continue
        nuevo.append(q)
    f.codigo = nuevo


def optimizar(prog):
    stats = {"propagación de constantes": 0, "plegado de constantes": 0, "temporales eliminados": 0}
    antes = prog.total()
    for f in prog.funciones.values():
        plegar_bloques(f, stats)
        eliminar_temporales(f, stats)
    reporte = [f"Instrucciones antes: {antes}", f"Instrucciones después: {prog.total()}"]
    reporte += [f"{k}: {v}" for k, v in stats.items()]
    return "\n".join(reporte)
