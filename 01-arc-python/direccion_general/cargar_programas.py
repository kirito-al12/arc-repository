def _pedir_campo(mensaje: str) -> str:
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("\nEste campo es obligatorio.")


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


def _simular_programas_desde_xlsx(ruta_xlsx: str) -> list[str]:
    """
    Simula la lectura de programas tecnólogos desde un archivo .xlsx.
    Si el archivo existe como texto/CSV renombrado o si solo se simula por nombre,
    genera una lista de ejemplo basada en el archivo para insertar en `programas`.
    """
    base_nombre = ruta_xlsx.rsplit("\\", 1)[-1].rsplit("/", 1)[-1].rsplit(".", 1)[0]
    return [
        f"Tecnólogo en Análisis y Desarrollo de Software ({base_nombre})",
        f"Tecnólogo en Gestión de Redes de Datos ({base_nombre})",
        f"Tecnólogo en Producción Agropecuaria ({base_nombre})",
    ]


def subir_programas_nivel_nacional(usuario):
    """Permite subir un programa manual o simular carga masiva desde un archivo .xlsx."""
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return

    try:
        id_direccion = usuario[0] if isinstance(usuario, (tuple, list)) else usuario

        print("\n=== SUBIR PROGRAMAS A NIVEL NACIONAL ===")
        print("1) Subir un programa manualmente")
        print("2) Simular carga masiva desde archivo (.xlsx)")
        modo = input("Seleccione el modo: ").strip()

        programas_a_subir = []

        if modo == "1":
            nombre_prog = _pedir_campo("Nombre del programa tecnólogo: ")
            programas_a_subir.append(nombre_prog)

        elif modo == "2":
            while True:
                ruta_xlsx = _pedir_campo("Ruta o nombre del archivo Excel (.xlsx): ")
                if ruta_xlsx.lower().endswith(".xlsx"):
                    break
                print("\nEl archivo debe tener extensión .xlsx (ejemplo: programas_nacionales.xlsx).")

            programas_a_subir = _simular_programas_desde_xlsx(ruta_xlsx)
            print(f"\nSimulación de lectura '{ruta_xlsx}' completada ({len(programas_a_subir)} programas detectados):")
            for idx, prog in enumerate(programas_a_subir, start=1):
                print(f"  {idx}. {prog}")

            confirmar = input("\n¿Desea cargar estos programas al catálogo nacional? (s/n): ").strip().lower()
            if confirmar != "s":
                print("\nCarga masiva cancelada.")
                return
        else:
            print("\nModo no válido.")
            return

        for nombre_programa in programas_a_subir:
            cursor.execute(
                """
                INSERT INTO programas (id_direccion_fk, nombre_programa)
                VALUES (%s, %s)
                """,
                (id_direccion, nombre_programa),
            )

        db.commit()
        print(f"\nSe subieron {len(programas_a_subir)} programa(s) al catálogo nacional correctamente.")

    except Exception as e:
        db.rollback()
        print(f"\nError al subir programas: {e}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()


def consultar_programas_existentes():
    """Consulta y muestra los programas registrados en la tabla nacional `programas`."""
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return

    try:
        cursor.execute(
            """
            SELECT id_programac, id_direccion_fk, nombre_programa
            FROM programas
            ORDER BY id_programac DESC
            """
        )
        programas = cursor.fetchall()

        print("\n=== PROGRAMAS EXISTENTES (CATÁLOGO NACIONAL) ===")
        if not programas:
            print("No hay programas cargados todavía.")
            return

        for idx, prog in enumerate(programas, start=1):
            id_prog = prog["id_programac"] if isinstance(prog, dict) else prog[0]
            id_dir = prog["id_direccion_fk"] if isinstance(prog, dict) else prog[1]
            nombre = prog["nombre_programa"] if isinstance(prog, dict) else prog[2]
            print(f"{idx}. [ID: {id_prog}] {nombre} (Dir. ID: {id_dir or 'N/A'})")

    except Exception as e:
        print(f"\nError al consultar programas existentes: {e}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()