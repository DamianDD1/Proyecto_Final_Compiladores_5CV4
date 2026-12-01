class Visitor:
    """Llama a visit_<Clase>(nodo). Si no existe el método, no hace nada."""

    def visit(self, nodo):
        metodo = getattr(self, "visit_" + type(nodo).__name__, None)
        if metodo is None:
            raise NotImplementedError(f"{type(self).__name__} no maneja {type(nodo).__name__}")
        return metodo(nodo)
