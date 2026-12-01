"""Generación de código de tres direcciones a partir del AST anotado.

El programa principal se genera como la función "@main". Las variables se
nombran con su nombre_ir (asignado por el semántico) para que el sombreado
de nombres no cause conflictos.
"""

from ..ast import nodes as n
from .tac import IRFunc, IRProgram, Quad


class GeneradorIR:
    def __init__(self):
        self.codigo = []
        self.n_temp = 0
        self.n_etiq = 0

    def temp(self):
        self.n_temp += 1
        return f"t{self.n_temp}"

    def etiqueta(self):
        self.n_etiq += 1
        return f"L{self.n_etiq}"

    def emit(self, op, a1=None, a2=None, res=None):
        self.codigo.append(Quad(op, a1, a2, res))

    def generar(self, prog):
        funciones = {}
        for f in prog.funciones:
            params = [p.simbolo.nombre_ir for p in f.params]
            funciones[f.nombre] = self.funcion(f.nombre, params, f.tipo_ret != "void", f.cuerpo.sentencias)
        funciones["@main"] = self.funcion("@main", [], False, prog.sentencias)
        return IRProgram(funciones)

    def funcion(self, nombre, params, retorna_valor, sentencias):
        self.codigo = []
        self.n_temp = 0
        for s in sentencias:
            self.sentencia(s)
        if not retorna_valor and (not self.codigo or self.codigo[-1].op != "return"):
            self.emit("return")
        return IRFunc(nombre, params, retorna_valor, self.codigo)

    def sentencia(self, s):
        if isinstance(s, n.Block):
            for x in s.sentencias:
                self.sentencia(x)
        elif isinstance(s, n.VarDecl):
            valor = self.expr(s.init) if s.init else (0 if s.tipo_decl == "int" else False)
            self.emit("copy", valor, res=s.simbolo.nombre_ir)
        elif isinstance(s, n.Assign):
            self.emit("copy", self.expr(s.valor), res=s.simbolo.nombre_ir)
        elif isinstance(s, n.If):
            l_sino, l_fin = self.etiqueta(), self.etiqueta()
            self.emit("iffalse", self.expr(s.cond), l_sino)
            self.sentencia(s.entonces)
            if s.sino:
                self.emit("goto", l_fin)
                self.emit("label", l_sino)
                self.sentencia(s.sino)
                self.emit("label", l_fin)
            else:
                self.emit("label", l_sino)
        elif isinstance(s, n.While):
            l_inicio, l_fin = self.etiqueta(), self.etiqueta()
            self.emit("label", l_inicio)
            self.emit("iffalse", self.expr(s.cond), l_fin)
            self.sentencia(s.cuerpo)
            self.emit("goto", l_inicio)
            self.emit("label", l_fin)
        elif isinstance(s, n.Print):
            self.emit("print", self.expr(s.valor), s.valor.tipo)
        elif isinstance(s, n.Return):
            self.emit("return", self.expr(s.valor) if s.valor else None)
        elif isinstance(s, n.CallStmt):
            self.llamada(s.llamada, guardar=False)

    def expr(self, e):
        """Genera el código de e y devuelve el operando con su valor."""
        if isinstance(e, (n.IntLit, n.BoolLit)):
            return e.valor
        if isinstance(e, n.Var):
            return e.simbolo.nombre_ir
        if isinstance(e, n.Unary):
            a = self.expr(e.operando)
            t = self.temp()
            self.emit("neg" if e.op == "-" else "not", a, res=t)
            return t
        if isinstance(e, n.Binary):
            a = self.expr(e.izq)
            b = self.expr(e.der)
            t = self.temp()
            self.emit(e.op, a, b, t)
            return t
        if isinstance(e, n.Call):
            return self.llamada(e, guardar=True)

    def llamada(self, c, guardar):
        valores = [self.expr(a) for a in c.args]
        for v in valores:
            self.emit("param", v)
        t = self.temp() if guardar else None
        self.emit("call", c.nombre, len(valores), t)
        return t


def generar_ir(prog):
    return GeneradorIR().generar(prog)
