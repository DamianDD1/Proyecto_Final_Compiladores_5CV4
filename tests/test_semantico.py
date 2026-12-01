import pytest

from minilang.errors import Reporter
from minilang.lexer import Lexer
from minilang.parser import Parser
from minilang.semantic import Analizador


def analizar(fuente):
    r = Reporter()
    prog = Parser(Lexer(fuente, r).scan_tokens(), r).parse()
    assert not r.hay_errores()
    tabla = Analizador(r).analizar(prog)
    return prog, tabla, r


def test_programa_correcto():
    _, _, r = analizar("""
        func bool par(int n) { return n / 2 * 2 == n; }
        int x = 4;
        if (par(x) && x > 0) { print(x); }
    """)
    assert r.codigos() == []


@pytest.mark.parametrize("fuente,codigo", [
    ("x = 1;", "E01"),
    ("int a = 1; int a = 2;", "E02"),
    ("int a = true;", "E03"),
    ("int a = 1 + true;", "E04"),
    ("if (1) { }", "E05"),
    ("int a = f(1);", "E06"),
    ("func int f(int a) { return a; } int b = f();", "E07"),
    ("func int f(int a) { return a; } int b = f(true);", "E07"),
    ("func void f() { return 1; }", "E08"),
    ("return 1;", "E08"),
    ("func int f(bool b) { if (b) { return 1; } }", "E09"),
])
def test_errores_semanticos(fuente, codigo):
    _, _, r = analizar(fuente)
    assert codigo in r.codigos()


def test_funciones_no_ven_variables_del_programa():
    _, _, r = analizar("int g = 1; func int f() { return g; }")
    assert "E01" in r.codigos()


def test_sombreado_y_tabla_de_simbolos():
    prog, tabla, r = analizar("int x = 1; { int x = 2; print(x); } print(x);")
    assert r.codigos() == []
    interna = prog.sentencias[1].sentencias[0]
    assert interna.simbolo.nombre_ir == "x.1"
    assert "programa" in tabla.volcar()
