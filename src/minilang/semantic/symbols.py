"""Tabla de símbolos con ámbitos anidados.

global      -> funciones
  programa  -> variables del programa principal (y sus bloques)
  func f    -> parámetros y variables de la función (y sus bloques)
Las funciones no ven las variables del programa principal.
"""

from dataclasses import dataclass, field


@dataclass
class Simbolo:
    nombre: str
    categoria: str          # variable, parametro, funcion
    tipo: str
    linea: int
    params: list = field(default_factory=list)
    ambito: str = ""
    nombre_ir: str = ""     # nombre único dentro de la función (x, x.1, ...)


class Ambito:
    def __init__(self, nombre, padre=None):
        self.nombre = nombre
        self.padre = padre
        self.simbolos = {}
        self.nivel = 0 if padre is None else padre.nivel + 1

    def buscar(self, nombre):
        a = self
        while a is not None:
            if nombre in a.simbolos:
                return a.simbolos[nombre]
            a = a.padre
        return None


class TablaSimbolos:
    def __init__(self):
        self.global_ = Ambito("global")
        self.actual = self.global_
        self.todos = [self.global_]

    def entrar(self, nombre, padre=None):
        self.actual = Ambito(nombre, padre or self.actual)
        self.todos.append(self.actual)

    def salir(self):
        self.actual = self.actual.padre

    def declarar(self, sim):
        """Devuelve False si el nombre ya existe en el ámbito actual."""
        if sim.nombre in self.actual.simbolos:
            return False
        sim.ambito = self.actual.nombre
        self.actual.simbolos[sim.nombre] = sim
        return True

    def buscar(self, nombre):
        return self.actual.buscar(nombre)

    def volcar(self):
        filas = [f"{'Ámbito':<16}{'Nivel':<7}{'Nombre':<12}{'Categoría':<11}{'Tipo':<25}{'Nombre IR':<10}Línea"]
        for a in self.todos:
            for s in a.simbolos.values():
                tipo = f"({', '.join(s.params)}) -> {s.tipo}" if s.categoria == "funcion" else s.tipo
                filas.append(f"{a.nombre:<16}{a.nivel:<7}{s.nombre:<12}{s.categoria:<11}{tipo:<25}{s.nombre_ir:<10}{s.linea}")
        return "\n".join(filas)
