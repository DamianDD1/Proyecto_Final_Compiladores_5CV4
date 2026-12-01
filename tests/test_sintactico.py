import pytest

from minilang.ast import nodes as n, prefija
from minilang.errors import Reporter
from minilang.lexer import Lexer
from minilang.parser import Parser


def parsear(fuente):
    r = Reporter()
    prog = Parser(Lexer(fuente, r).scan_tokens(), r).parse()
    return prog, r


@pytest.mark.parametrize("entrada,esperado", [
    ("a + b * c", "(+ a (* b c))"),
    ("(a + b) * c", "(* (+ a b) c)"),
    ("a - b - c", "(- (- a b) c)"),
    ("a < b + 1", "(< a (+ b 1))"),
    ("a || b && c", "(|| a (&& b c))"),
    ("!a && b == c", "(&& (! a) (== b c))"),
    ("-x * f(1, y)", "(* (- x) (f 1 y))"),
])
def test_precedencia_y_asociatividad(entrada, esperado):
    prog, r = parsear(f"x = {entrada};")
    assert not r.hay_errores()
    assert prefija(prog.sentencias[0].valor) == esperado


def test_programa_completo():
    prog, r = parsear("""
        func int suma(int a, int b) { return a + b; }
        int x = suma(1, 2);
        if (x > 2) { print(x); } else { x = 0; }
        while (x < 10) { x = x + 1; }
        suma(3, 4);
    """)
    assert not r.hay_errores()
    assert len(prog.funciones) == 1
    assert [type(s) for s in prog.sentencias] == [n.VarDecl, n.If, n.While, n.CallStmt]


def test_reporta_varios_errores():
    _, r = parsear("int a = 5\nint b = ;\nprint(a;\nint c = 1;")
    assert r.codigos() == ["S01", "S02", "S01"]


def test_sentencia_invalida():
    _, r = parsear("else { }")
    assert "S03" in r.codigos()
