def pedir_campo(mensaje):
    """Repite la pregunta hasta que el usuario escriba algo."""
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("\nEste campo es obligatorio.")