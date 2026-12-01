"""Compilador de MiniLang.

Uso:
    python minilangc.py programa.min            compila y ejecuta
    python minilangc.py programa.min -O0        sin optimización
    python minilangc.py programa.min --emit DIR guarda tokens, AST, tabla, IR y .vm en DIR
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

# En Windows la consola puede no usar UTF-8; así los acentos siempre se ven bien.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from minilang.backend import ejecutar          # noqa: E402
from minilang.compilador import compilar       # noqa: E402
from minilang.errors import ErrorEjecucion     # noqa: E402


def main(args):
    if not args or args[0].startswith("-"):
        print(__doc__)
        return 1
    archivo = Path(args[0])
    if not archivo.exists():
        print(f"No existe el archivo {archivo}")
        return 1

    r = compilar(archivo.read_text(encoding="utf-8"), optimizar_ir="-O0" not in args)

    if "--emit" in args:
        destino = Path(args[args.index("--emit") + 1])
        destino.mkdir(parents=True, exist_ok=True)
        for nombre, contenido in r.artefactos().items():
            (destino / nombre).write_text(contenido + "\n", encoding="utf-8")

    if not r.ok:
        for e in r.reporter.errores:
            print(e)
        print(f"Compilación fallida: {len(r.reporter.errores)} error(es)")
        return 2

    salida = []
    try:
        ejecutar(r.vm, salida)
        codigo = 0
    except ErrorEjecucion as e:
        salida.append(f"Error de ejecución: {e}")
        codigo = 3
    print("\n".join(salida))
    return codigo


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
