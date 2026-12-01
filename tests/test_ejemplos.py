"""Ejecuta cada programa de examples/ con el comando real y compara con lo esperado."""

import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]

ESPERADO = {
    "factorial": (0, "1\n2\n6\n24\n120\n720\ntrue\n"),
    "fibonacci": (0, "0\n1\n1\n2\n3\n5\n8\n13\n21\n34\n"),
    "mayor": (0, "12\n25\ntrue\ntrue\n100\n12\n"),
    "error_lexico": (2, None),
    "error_sintactico": (2, None),
    "error_semantico": (2, None),
}


@pytest.mark.parametrize("nombre", ESPERADO)
def test_ejemplo(nombre):
    p = subprocess.run([sys.executable, "minilangc.py", f"examples/{nombre}.min"],
                       capture_output=True, text=True, encoding="utf-8", cwd=RAIZ)
    codigo, salida = ESPERADO[nombre]
    assert p.returncode == codigo
    if salida is not None:
        assert p.stdout == salida
    else:
        assert "Compilación fallida" in p.stdout
