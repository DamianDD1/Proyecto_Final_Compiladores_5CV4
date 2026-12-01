"""Nodos del AST. El analizador semántico llena los campos tipo y simbolo."""

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass(kw_only=True)
class Node:
    linea: int = 0
    columna: int = 0

    def accept(self, visitor):
        return visitor.visit(self)


# ---------- Expresiones ----------

@dataclass(kw_only=True)
class Expr(Node):
    tipo: Optional[str] = None


@dataclass
class IntLit(Expr):
    valor: int


@dataclass
class BoolLit(Expr):
    valor: bool


@dataclass
class Var(Expr):
    nombre: str
    simbolo: Any = field(default=None, compare=False)


@dataclass
class Unary(Expr):
    op: str
    operando: Expr


@dataclass
class Binary(Expr):
    op: str
    izq: Expr
    der: Expr


@dataclass
class Call(Expr):
    nombre: str
    args: list
    simbolo: Any = field(default=None, compare=False)


# ---------- Sentencias ----------

@dataclass
class Block(Node):
    sentencias: list


@dataclass
class VarDecl(Node):
    tipo_decl: str
    nombre: str
    init: Optional[Expr]
    simbolo: Any = field(default=None, compare=False)


@dataclass
class Assign(Node):
    nombre: str
    valor: Expr
    simbolo: Any = field(default=None, compare=False)


@dataclass
class If(Node):
    cond: Expr
    entonces: Block
    sino: Optional[Block]


@dataclass
class While(Node):
    cond: Expr
    cuerpo: Block


@dataclass
class Print(Node):
    valor: Expr


@dataclass
class Return(Node):
    valor: Optional[Expr]


@dataclass
class CallStmt(Node):
    llamada: Call


# ---------- Declaraciones ----------

@dataclass
class Param(Node):
    tipo_decl: str
    nombre: str
    simbolo: Any = field(default=None, compare=False)


@dataclass
class FuncDecl(Node):
    nombre: str
    tipo_ret: str
    params: list
    cuerpo: Block
    simbolo: Any = field(default=None, compare=False)


@dataclass
class Program(Node):
    funciones: list
    sentencias: list
