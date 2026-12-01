"""Manejo de errores compartido por todas las fases."""

from dataclasses import dataclass, field


@dataclass
class Error:
    fase: str        # léxico, sintáctico, semántico
    codigo: str
    mensaje: str
    linea: int
    columna: int

    def __str__(self):
        return f"[{self.codigo}] error {self.fase} en línea {self.linea}, columna {self.columna}: {self.mensaje}"


@dataclass
class Reporter:
    errores: list = field(default_factory=list)

    def error(self, fase, codigo, mensaje, linea, columna):
        self.errores.append(Error(fase, codigo, mensaje, linea, columna))

    def hay_errores(self):
        return len(self.errores) > 0

    def codigos(self):
        return [e.codigo for e in self.errores]


class ErrorEjecucion(Exception):
    pass
