"""Análisis semántico: resolución de nombres y comprobación de tipos.

Primero se registran todas las funciones (así se permiten la recursión y
las llamadas a funciones declaradas más abajo) y después se revisan los
cuerpos y el programa principal. El tipo "error" evita mensajes repetidos
cuando una subexpresión ya estaba mal.
"""

from ..ast import nodes as n
from ..ast.visitor import Visitor
from ..errors import Reporter
from .symbols import Simbolo, TablaSimbolos


def siempre_retorna(s):
    if isinstance(s, n.Return):
        return True
    if isinstance(s, n.Block):
        return any(siempre_retorna(x) for x in s.sentencias)
    if isinstance(s, n.If):
        return s.sino is not None and siempre_retorna(s.entonces) and siempre_retorna(s.sino)
    return False


class Analizador(Visitor):
    def __init__(self, reporter=None):
        self.reporter = reporter or Reporter()
        self.tabla = TablaSimbolos()
        self.funcion = None
        self.nombres_ir = set()

    def error(self, codigo, mensaje, nodo):
        self.reporter.error("semántico", codigo, mensaje, nodo.linea, nodo.columna)

    def declarar_var(self, nombre, tipo, categoria, nodo):
        sim = Simbolo(nombre, categoria, tipo, nodo.linea)
        if not self.tabla.declarar(sim):
            self.error("E02", f"'{nombre}' ya está declarado en este ámbito", nodo)
        # nombre único para la IR cuando hay sombreado
        nombre_ir, k = nombre, 1
        while nombre_ir in self.nombres_ir:
            nombre_ir = f"{nombre}.{k}"
            k += 1
        self.nombres_ir.add(nombre_ir)
        sim.nombre_ir = nombre_ir
        return sim

    # ---------- programa ----------

    def analizar(self, prog):
        for f in prog.funciones:
            sim = Simbolo(f.nombre, "funcion", f.tipo_ret, f.linea,
                          params=[p.tipo_decl for p in f.params], nombre_ir=f.nombre)
            if not self.tabla.declarar(sim):
                self.error("E02", f"la función '{f.nombre}' ya está declarada", f)
            f.simbolo = sim

        for f in prog.funciones:
            self.funcion = f.simbolo
            self.nombres_ir = set()
            self.tabla.entrar("func " + f.nombre, self.tabla.global_)
            for p in f.params:
                p.simbolo = self.declarar_var(p.nombre, p.tipo_decl, "parametro", p)
            for s in f.cuerpo.sentencias:
                self.visit(s)
            self.tabla.salir()
            if f.tipo_ret != "void" and not siempre_retorna(f.cuerpo):
                self.error("E09", f"la función '{f.nombre}' no devuelve un valor en todos los casos", f)

        self.funcion = None
        self.nombres_ir = set()
        self.tabla.entrar("programa", self.tabla.global_)
        for s in prog.sentencias:
            self.visit(s)
        self.tabla.salir()
        return self.tabla

    # ---------- sentencias ----------

    def visit_Block(self, b):
        self.tabla.entrar(f"bloque línea {b.linea}")
        for s in b.sentencias:
            self.visit(s)
        self.tabla.salir()

    def visit_VarDecl(self, d):
        if d.init is not None:
            t = self.visit(d.init)
            if t not in ("error", d.tipo_decl):
                self.error("E03", f"no se puede asignar {t} a '{d.nombre}' de tipo {d.tipo_decl}", d)
        d.simbolo = self.declarar_var(d.nombre, d.tipo_decl, "variable", d)

    def visit_Assign(self, a):
        t = self.visit(a.valor)
        sim = self.tabla.buscar(a.nombre)
        if sim is None or sim.categoria == "funcion":
            self.error("E01", f"variable '{a.nombre}' no declarada", a)
            return
        a.simbolo = sim
        if t not in ("error", sim.tipo):
            self.error("E03", f"no se puede asignar {t} a '{a.nombre}' de tipo {sim.tipo}", a)

    def condicion(self, cond, nodo):
        t = self.visit(cond)
        if t not in ("error", "bool"):
            self.error("E05", f"la condición debe ser bool, no {t}", nodo)

    def visit_If(self, s):
        self.condicion(s.cond, s)
        self.visit(s.entonces)
        if s.sino:
            self.visit(s.sino)

    def visit_While(self, s):
        self.condicion(s.cond, s)
        self.visit(s.cuerpo)

    def visit_Print(self, p):
        t = self.visit(p.valor)
        if t == "void":
            self.error("E04", "no se puede imprimir el resultado de una función void", p)

    def visit_Return(self, r):
        t = self.visit(r.valor) if r.valor else "void"
        if self.funcion is None:
            self.error("E08", "return fuera de una función", r)
        elif t not in ("error", self.funcion.tipo):
            self.error("E08", f"'{self.funcion.nombre}' debe devolver {self.funcion.tipo}, no {t}", r)

    def visit_CallStmt(self, s):
        self.visit(s.llamada)

    # ---------- expresiones (devuelven el tipo) ----------

    def visit_IntLit(self, e):
        e.tipo = "int"
        return e.tipo

    def visit_BoolLit(self, e):
        e.tipo = "bool"
        return e.tipo

    def visit_Var(self, e):
        sim = self.tabla.buscar(e.nombre)
        if sim is None or sim.categoria == "funcion":
            self.error("E01", f"variable '{e.nombre}' no declarada", e)
            e.tipo = "error"
        else:
            e.simbolo = sim
            e.tipo = sim.tipo
        return e.tipo

    def visit_Unary(self, e):
        t = self.visit(e.operando)
        esperado = "int" if e.op == "-" else "bool"
        if t == "error":
            e.tipo = "error"
        elif t != esperado:
            self.error("E04", f"el operador '{e.op}' requiere {esperado}, no {t}", e)
            e.tipo = "error"
        else:
            e.tipo = esperado
        return e.tipo

    def visit_Binary(self, e):
        ti, td = self.visit(e.izq), self.visit(e.der)
        if "error" in (ti, td):
            e.tipo = "error"
            return e.tipo
        if e.op in ("+", "-", "*", "/"):
            ok, res = ti == td == "int", "int"
        elif e.op in ("<", "<=", ">", ">="):
            ok, res = ti == td == "int", "bool"
        elif e.op in ("&&", "||"):
            ok, res = ti == td == "bool", "bool"
        else:  # == !=
            ok, res = ti == td and ti != "void", "bool"
        if ok:
            e.tipo = res
        else:
            self.error("E04", f"tipos incompatibles para '{e.op}': {ti} y {td}", e)
            e.tipo = "error"
        return e.tipo

    def visit_Call(self, e):
        tipos = [self.visit(a) for a in e.args]
        sim = self.tabla.buscar(e.nombre)
        if sim is None or sim.categoria != "funcion":
            self.error("E06", f"'{e.nombre}' no es una función declarada", e)
            e.tipo = "error"
            return e.tipo
        e.simbolo = sim
        e.tipo = sim.tipo
        if len(tipos) != len(sim.params):
            self.error("E07", f"'{e.nombre}' espera {len(sim.params)} argumento(s) y recibió {len(tipos)}", e)
        else:
            for i, (t, esperado) in enumerate(zip(tipos, sim.params), 1):
                if t not in ("error", esperado):
                    self.error("E07", f"el argumento {i} de '{e.nombre}' debe ser {esperado}, no {t}", e)
        return e.tipo
