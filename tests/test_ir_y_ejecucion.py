from minilang.backend import ejecutar
from minilang.compilador import compilar
from minilang.errors import ErrorEjecucion
import pytest


def compilado(fuente, opt=True):
    r = compilar(fuente, optimizar_ir=opt)
    assert r.ok, [str(e) for e in r.reporter.errores]
    return r


def test_codigo_de_tres_direcciones():
    r = compilado("int a = 1; int c = a + 2 * a;", opt=False)
    assert "t1 = 2 * a" in r.ir_texto
    assert "t2 = a + t1" in r.ir_texto
    assert "c = t2" in r.ir_texto


def test_while_genera_etiquetas_y_saltos():
    r = compilado("int i = 0; while (i < 3) { i = i + 1; }", opt=False)
    for linea in ["L1:", "ifFalse t1 goto L2", "goto L1", "L2:"]:
        assert linea in r.ir_texto


def test_plegado_y_propagacion_de_constantes():
    r = compilado("int a = 2 * 3; int b = a + 4; print(b);")
    assert "a = 6" in r.ir_opt_texto
    assert "b = 10" in r.ir_opt_texto
    assert "print 10" in r.ir_opt_texto


def test_misma_salida_con_y_sin_optimizar():
    fuente = """
        func int f(int n) { if (n <= 1) { return 1; } return n * f(n - 1); }
        int k = 2 + 3;
        print(f(k));
        print(7 / 2 - 1 * 0);
        print(-7 / 2);
        print(k > 4 && !(k == 6));
    """
    esperado = ["120", "3", "-3", "true"]
    assert ejecutar(compilado(fuente).vm) == esperado
    assert ejecutar(compilado(fuente, opt=False).vm) == esperado


def test_division_entre_cero_en_ejecucion():
    r = compilado("int z = 0; print(10 / z);")
    with pytest.raises(ErrorEjecucion):
        ejecutar(r.vm)


def test_division_entre_cero_no_se_pliega():
    r = compilado("int x = 1 / 0;")
    assert "1 / 0" in r.ir_opt_texto
