"""Analizador léxico de MiniLang (basado en el lexer de la PE2)."""

from ..errors import Reporter
from .tokens import Token, TokenType

KEYWORDS = {
    "int": TokenType.KW_INT,
    "bool": TokenType.KW_BOOL,
    "void": TokenType.KW_VOID,
    "if": TokenType.KW_IF,
    "else": TokenType.KW_ELSE,
    "while": TokenType.KW_WHILE,
    "print": TokenType.KW_PRINT,
    "func": TokenType.KW_FUNC,
    "return": TokenType.KW_RETURN,
    "true": TokenType.BOOL_LITERAL,
    "false": TokenType.BOOL_LITERAL,
}

SINGLE_CHAR = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    ";": TokenType.SEMICOLON,
    ",": TokenType.COMMA,
}


class Lexer:
    def __init__(self, source, reporter=None):
        self.source = source
        self.reporter = reporter or Reporter()
        self.tokens = []
        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1
        self.token_line = 1
        self.token_column = 1

    def at_end(self):
        return self.current >= len(self.source)

    def peek(self):
        return "\0" if self.at_end() else self.source[self.current]

    def peek_next(self):
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def advance(self):
        ch = self.source[self.current]
        self.current += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def match(self, expected):
        if self.peek() != expected:
            return False
        self.advance()
        return True

    def add_token(self, ttype, literal=None):
        lexeme = self.source[self.start:self.current]
        self.tokens.append(Token(ttype, lexeme, literal, self.token_line, self.token_column))

    def add_error(self, codigo, mensaje):
        self.reporter.error("léxico", codigo, mensaje, self.token_line, self.token_column)
        self.add_token(TokenType.ERROR)

    def scan_tokens(self):
        while not self.at_end():
            self.start = self.current
            self.token_line = self.line
            self.token_column = self.column
            self.scan_token()
        self.tokens.append(Token(TokenType.EOF, "", None, self.line, self.column))
        return self.tokens

    def scan_token(self):
        ch = self.advance()

        if ch in " \t\r\n":
            return
        if ch == "/":
            if self.match("/"):
                while not self.at_end() and self.peek() != "\n":
                    self.advance()
            elif self.match("*"):
                self.block_comment()
            else:
                self.add_token(TokenType.SLASH)
            return
        if ch in SINGLE_CHAR:
            self.add_token(SINGLE_CHAR[ch])
            return
        if ch == "=":
            self.add_token(TokenType.EQ if self.match("=") else TokenType.ASSIGN)
            return
        if ch == "!":
            self.add_token(TokenType.NE if self.match("=") else TokenType.NOT)
            return
        if ch == "<":
            self.add_token(TokenType.LE if self.match("=") else TokenType.LT)
            return
        if ch == ">":
            self.add_token(TokenType.GE if self.match("=") else TokenType.GT)
            return
        if ch == "&" and self.match("&"):
            self.add_token(TokenType.AND)
            return
        if ch == "|" and self.match("|"):
            self.add_token(TokenType.OR)
            return
        if ch.isalpha() or ch == "_":
            self.identifier()
            return
        if ch.isdigit():
            self.number()
            return
        self.add_error("L01", f"carácter no reconocido '{ch}'")

    def block_comment(self):
        while not self.at_end():
            if self.peek() == "*" and self.peek_next() == "/":
                self.advance()
                self.advance()
                return
            self.advance()
        self.add_error("L03", "comentario de bloque sin cerrar")

    def identifier(self):
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        lexeme = self.source[self.start:self.current]
        ttype = KEYWORDS.get(lexeme, TokenType.ID)
        if ttype == TokenType.BOOL_LITERAL:
            self.add_token(ttype, lexeme == "true")
        else:
            self.add_token(ttype)

    def number(self):
        # Se consume toda la secuencia de dígitos (consumo maximal, PE1)
        while self.peek().isdigit():
            self.advance()
        lexeme = self.source[self.start:self.current]
        if len(lexeme) > 1 and lexeme[0] == "0":
            self.add_error("L02", f"entero con cero inicial '{lexeme}'")
        else:
            self.add_token(TokenType.INT_LITERAL, int(lexeme))
