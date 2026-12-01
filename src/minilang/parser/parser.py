"""Analizador sintáctico descendente recursivo (basado en la PE3).

Un método por no terminal y un token de lookahead. Las producciones
E' -> op T E' | ε (sin recursión izquierda) se escriben como ciclos while.
Ante un error se usa modo pánico: se descartan tokens hasta ';' o '}'
y se sigue analizando, para poder reportar más de un error.
"""

from ..ast import nodes as n
from ..errors import Reporter
from ..lexer.tokens import TokenType as T

TIPOS = {T.KW_INT: "int", T.KW_BOOL: "bool"}
INICIO_SENTENCIA = {T.KW_INT, T.KW_BOOL, T.ID, T.KW_IF, T.KW_WHILE,
                    T.KW_PRINT, T.KW_RETURN, T.LBRACE, T.KW_FUNC}

NIVELES = [
    {T.OR: "||"},
    {T.AND: "&&"},
    {T.EQ: "==", T.NE: "!="},
    {T.LT: "<", T.LE: "<=", T.GT: ">", T.GE: ">="},
    {T.PLUS: "+", T.MINUS: "-"},
    {T.STAR: "*", T.SLASH: "/"},
]


class ErrorSintactico(Exception):
    pass


class Parser:
    def __init__(self, tokens, reporter=None):
        # Los tokens ERROR ya los reportó el lexer
        self.tokens = [t for t in tokens if t.type != T.ERROR]
        self.reporter = reporter or Reporter()
        self.i = 0

    # ---------- utilidades ----------

    @property
    def actual(self):
        return self.tokens[self.i]

    def check(self, *tipos):
        return self.actual.type in tipos

    def avanzar(self):
        tok = self.actual
        if tok.type != T.EOF:
            self.i += 1
        return tok

    def error(self, codigo, mensaje):
        tok = self.actual
        self.reporter.error("sintáctico", codigo, mensaje, tok.line, tok.column)
        return ErrorSintactico()

    def match(self, tipo, que):
        if self.check(tipo):
            return self.avanzar()
        encontrado = self.actual.lexeme or "fin de archivo"
        raise self.error("S01", f"se esperaba {que} pero se encontró '{encontrado}'")

    def sincronizar(self):
        inicio = self.i
        while not self.check(T.EOF):
            if self.check(T.SEMICOLON):
                self.avanzar()
                return
            if self.check(T.RBRACE) or self.actual.type in INICIO_SENTENCIA:
                break
            self.avanzar()
        if self.i == inicio:      # garantiza avanzar al menos un token
            self.avanzar()

    # ---------- programa ----------

    def parse(self):
        funciones, sentencias = [], []
        while not self.check(T.EOF):
            try:
                if self.check(T.KW_FUNC):
                    funciones.append(self.funcion())
                else:
                    sentencias.append(self.sentencia())
            except ErrorSintactico:
                self.sincronizar()
        return n.Program(funciones, sentencias, linea=1, columna=1)

    def funcion(self):
        kw = self.avanzar()
        if not self.check(T.KW_INT, T.KW_BOOL, T.KW_VOID):
            raise self.error("S01", "se esperaba el tipo de retorno (int, bool o void)")
        tipo_ret = self.avanzar().lexeme
        nombre = self.match(T.ID, "el nombre de la función")
        self.match(T.LPAREN, "'('")
        params = []
        if not self.check(T.RPAREN):
            params.append(self.parametro())
            while self.check(T.COMMA):
                self.avanzar()
                params.append(self.parametro())
        self.match(T.RPAREN, "')'")
        cuerpo = self.bloque()
        return n.FuncDecl(nombre.lexeme, tipo_ret, params, cuerpo, linea=kw.line, columna=kw.column)

    def parametro(self):
        if not self.check(T.KW_INT, T.KW_BOOL):
            raise self.error("S01", "se esperaba el tipo del parámetro")
        tipo = self.avanzar()
        nombre = self.match(T.ID, "el nombre del parámetro")
        return n.Param(TIPOS[tipo.type], nombre.lexeme, linea=tipo.line, columna=tipo.column)

    def bloque(self):
        llave = self.match(T.LBRACE, "'{'")
        sentencias = []
        while not self.check(T.RBRACE, T.EOF):
            try:
                sentencias.append(self.sentencia())
            except ErrorSintactico:
                self.sincronizar()
        self.match(T.RBRACE, "'}'")
        return n.Block(sentencias, linea=llave.line, columna=llave.column)

    # ---------- sentencias ----------

    def sentencia(self):
        tok = self.actual
        if tok.type in TIPOS:
            self.avanzar()
            nombre = self.match(T.ID, "un identificador")
            init = None
            if self.check(T.ASSIGN):
                self.avanzar()
                init = self.expr()
            self.match(T.SEMICOLON, "';'")
            return n.VarDecl(TIPOS[tok.type], nombre.lexeme, init, linea=nombre.line, columna=nombre.column)

        if tok.type == T.ID:
            self.avanzar()
            if self.check(T.LPAREN):
                llamada = self.llamada(tok)
                self.match(T.SEMICOLON, "';'")
                return n.CallStmt(llamada, linea=tok.line, columna=tok.column)
            self.match(T.ASSIGN, "'=' o '('")
            valor = self.expr()
            self.match(T.SEMICOLON, "';'")
            return n.Assign(tok.lexeme, valor, linea=tok.line, columna=tok.column)

        if tok.type == T.KW_IF:
            self.avanzar()
            self.match(T.LPAREN, "'(' después de if")
            cond = self.expr()
            self.match(T.RPAREN, "')'")
            entonces = self.bloque()
            sino = None
            if self.check(T.KW_ELSE):
                self.avanzar()
                sino = self.bloque()
            return n.If(cond, entonces, sino, linea=tok.line, columna=tok.column)

        if tok.type == T.KW_WHILE:
            self.avanzar()
            self.match(T.LPAREN, "'(' después de while")
            cond = self.expr()
            self.match(T.RPAREN, "')'")
            return n.While(cond, self.bloque(), linea=tok.line, columna=tok.column)

        if tok.type == T.KW_PRINT:
            self.avanzar()
            self.match(T.LPAREN, "'(' después de print")
            valor = self.expr()
            self.match(T.RPAREN, "')'")
            self.match(T.SEMICOLON, "';'")
            return n.Print(valor, linea=tok.line, columna=tok.column)

        if tok.type == T.KW_RETURN:
            self.avanzar()
            valor = None if self.check(T.SEMICOLON) else self.expr()
            self.match(T.SEMICOLON, "';'")
            return n.Return(valor, linea=tok.line, columna=tok.column)

        if tok.type == T.LBRACE:
            return self.bloque()

        raise self.error("S03", f"sentencia inválida, se encontró '{tok.lexeme or 'fin de archivo'}'")

    # ---------- expresiones ----------

    def expr(self, nivel=0):
        # Un nivel de NIVELES por precedencia; todos asociativos a la izquierda.
        if nivel == len(NIVELES):
            return self.unario()
        izq = self.expr(nivel + 1)
        while self.actual.type in NIVELES[nivel]:
            op = self.avanzar()
            der = self.expr(nivel + 1)
            izq = n.Binary(NIVELES[nivel][op.type], izq, der, linea=op.line, columna=op.column)
        return izq

    def unario(self):
        if self.check(T.MINUS, T.NOT):
            op = self.avanzar()
            return n.Unary(op.lexeme, self.unario(), linea=op.line, columna=op.column)
        return self.primario()

    def primario(self):
        tok = self.actual
        if tok.type == T.INT_LITERAL:
            self.avanzar()
            return n.IntLit(tok.literal, linea=tok.line, columna=tok.column)
        if tok.type == T.BOOL_LITERAL:
            self.avanzar()
            return n.BoolLit(tok.literal, linea=tok.line, columna=tok.column)
        if tok.type == T.ID:
            self.avanzar()
            if self.check(T.LPAREN):
                return self.llamada(tok)
            return n.Var(tok.lexeme, linea=tok.line, columna=tok.column)
        if tok.type == T.LPAREN:
            self.avanzar()
            e = self.expr()
            self.match(T.RPAREN, "')'")
            return e
        raise self.error("S02", f"se esperaba una expresión pero se encontró '{tok.lexeme or 'fin de archivo'}'")

    def llamada(self, nombre):
        self.match(T.LPAREN, "'('")
        args = []
        if not self.check(T.RPAREN):
            args.append(self.expr())
            while self.check(T.COMMA):
                self.avanzar()
                args.append(self.expr())
        self.match(T.RPAREN, "')'")
        return n.Call(nombre.lexeme, args, linea=nombre.line, columna=nombre.column)
