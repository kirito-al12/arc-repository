from usuarios.acciones import pedir_campo


def _obtener_conexion_y_cursor():
    from usuarios.conexion import conectar

    res = conectar()
    if isinstance(res, (tuple, list)):
        if len(res) >= 2:
            return res[0], res[1]
        if len(res) == 1:
            return res[0], None
    if res is not None and hasattr(res, "cursor"):
        return res, res.cursor(dictionary=True)
    return None, None


def cargar_programa_nivel_nacional(usuario):
    """Permite a Dirección General subir programas al catálogo nacional (`programas`)."""
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return

    try:
        id_direccion = usuario[0] if isinstance(usuario, (tuple, list)) else usuario

        print("\n=== CARGA DE PROGRAMA A NIVEL NACIONAL ===")
        nombre_programa = pedir_campo("Nombre del programa tecnólogo: ")

        cursor.execute(
            """
            INSERT INTO programas (id_direccion_fk, nombre_programa)
            VALUES (%s, %s)
            """,
            (id_direccion, nombre_programa),
        )
        db.commit()

        print(f"\nPrograma '{nombre_programa}' subido al catálogo nacional correctamente.")

    except Exception as e:
        db.rollback()
        print(f"\nError al subir el programa: {e}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()