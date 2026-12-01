"""Une todas las fases del compilador."""

from .ast import arbol_texto
from .backend import generar_vm
from .errors import Reporter
from .ir import generar_ir
from .lexer import Lexer
from .optimizer import optimizar
from .parser import Parser
from .semantic import Analizador


class Resultado:
    def __init__(self):
        self.reporter = Reporter()
        self.tokens = None
        self.ast = None
        self.tabla = None
        self.ir_texto = None
        self.ir_opt_texto = None
        self.reporte_opt = None
        self.vm = None

    @property
    def ok(self):
        return not self.reporter.hay_errores()

    def artefactos(self):
        a = {"tokens.txt": "\n".join(repr(t) for t in self.tokens)}
        if self.ast is not None:
            a["ast.txt"] = arbol_texto(self.ast)
        if self.tabla is not None:
            a["simbolos.txt"] = self.tabla.volcar()
        if self.vm is not None:
            a["ir.txt"] = self.ir_texto
            a["ir_optimizada.txt"] = self.ir_opt_texto
            a["optimizacion.txt"] = self.reporte_opt
            a["programa.vm"] = self.vm.texto()
        return a


def compilar(fuente, optimizar_ir=True):
    r = Resultado()

    # Fase 1 y 2: léxico y sintáctico (se reportan juntos)
    r.tokens = Lexer(fuente, r.reporter).scan_tokens()
    ast = Parser(r.tokens, r.reporter).parse()
    if not r.ok:
        return r
    r.ast = ast

    # Fase 3: semántico (si falla no se genera código)
    r.tabla = Analizador(r.reporter).analizar(r.ast)
    if not r.ok:
        return r

    # Fase 4, 5 y 6: IR, optimización y código objetivo
    ir = generar_ir(r.ast)
    r.ir_texto = ir.texto()
    r.reporte_opt = optimizar(ir) if optimizar_ir else "Optimizador desactivado (-O0)"
    r.ir_opt_texto = ir.texto()
    r.vm = generar_vm(ir)
    return r
