from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    # Palabras reservadas
    KW_INT = auto()
    KW_BOOL = auto()
    KW_VOID = auto()
    KW_IF = auto()
    KW_ELSE = auto()
    KW_WHILE = auto()
    KW_PRINT = auto()
    KW_FUNC = auto()
    KW_RETURN = auto()

    # Literales e identificadores
    INT_LITERAL = auto()
    BOOL_LITERAL = auto()
    ID = auto()

    # Operadores
    PLUS = auto()     # +
    MINUS = auto()    # -
    STAR = auto()     # *
    SLASH = auto()    # /
    ASSIGN = auto()   # =
    EQ = auto()       # ==
    NE = auto()       # !=
    LT = auto()       # <
    LE = auto()       # <=
    GT = auto()       # >
    GE = auto()       # >=
    AND = auto()      # &&
    OR = auto()       # ||
    NOT = auto()      # !

    # Delimitadores
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    SEMICOLON = auto()
    COMMA = auto()

    EOF = auto()
    ERROR = auto()


@dataclass
class Token:
    type: TokenType
    lexeme: str
    literal: object
    line: int
    column: int

    def __repr__(self):
        return f"{self.type.name} lexema='{self.lexeme}' valor={self.literal} linea={self.line} col={self.column}"
