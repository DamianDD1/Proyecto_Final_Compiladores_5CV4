from minilang.errors import Reporter
from minilang.lexer import Lexer, TokenType as T


def tipos(fuente):
    return [t.type for t in Lexer(fuente).scan_tokens()][:-1]


def test_palabras_reservadas_e_identificadores():
    assert tipos("if if2 while func return x_1 true") == [
        T.KW_IF, T.ID, T.KW_WHILE, T.KW_FUNC, T.KW_RETURN, T.ID, T.BOOL_LITERAL]


def test_operadores():
    assert tipos("== = != ! <= < >= > && || + - * /") == [
        T.EQ, T.ASSIGN, T.NE, T.NOT, T.LE, T.LT, T.GE, T.GT,
        T.AND, T.OR, T.PLUS, T.MINUS, T.STAR, T.SLASH]


def test_comentarios_y_espacios_se_ignoran():
    assert tipos("x = 1; // comentario\n/* otro\ncomentario */ y") == [
        T.ID, T.ASSIGN, T.INT_LITERAL, T.SEMICOLON, T.ID]


def test_posicion_de_los_tokens():
    toks = Lexer("int x\n  = 5;").scan_tokens()
    assert [(t.line, t.column) for t in toks[:4]] == [(1, 1), (1, 5), (2, 3), (2, 5)]


def test_errores_lexicos():
    r = Reporter()
    Lexer("int x = 01; y @ z; /* sin cerrar", r).scan_tokens()
    assert r.codigos() == ["L02", "L01", "L03"]


def test_siempre_termina_con_eof():
    assert Lexer("").scan_tokens()[-1].type == T.EOF
