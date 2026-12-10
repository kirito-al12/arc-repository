from datetime import datetime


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


def _extraer_id_usuario(usuario):
    if isinstance(usuario, dict):
        return usuario.get("id_usuario") or usuario.get("id")
    if isinstance(usuario, (tuple, list)):
        return usuario[0] if usuario else None
    if usuario is not None:
        return getattr(usuario, "id_usuario", None) or getattr(usuario, "id", None)
    return usuario


def _generar_nuevo_codigo_programa(codigo_actual: str | None, id_prog) -> str:
    """Genera un código nuevo distinto al anterior cuando se actualiza el programa."""
    sello = datetime.now().strftime("%Y%m%d%H%M")
    base = (codigo_actual or f"PROG-{id_prog}").strip()
    if "-ACT" in base.upper():
        raiz = base.split("-ACT", 1)[0]
        return f"{raiz}-ACT-{sello}"
    return f"{base}-ACT-{sello}"


def _simular_programas_desde_xlsx(ruta_xlsx: str) -> list[dict]:
    """
    Simula la lectura de programas tecnólogos y sus códigos desde un archivo .xlsx.
    Retorna una lista de diccionarios con `nombre_programa` y `codigo_programa`.
    """
    base_nombre = ruta_xlsx.rsplit("\\", 1)[-1].rsplit("/", 1)[-1].rsplit(".", 1)[0].upper()
    prefijo = "".join(ch for ch in base_nombre if ch.isalnum())[:6] or "XLSX"
    return [
        {
            "nombre_programa": f"Tecnólogo en Análisis y Desarrollo de Software ({base_nombre})",
            "codigo_programa": f"{prefijo}-ADSO-01",
        },
        {
            "nombre_programa": f"Tecnólogo en Gestión de Redes de Datos ({base_nombre})",
            "codigo_programa": f"{prefijo}-GRD-02",
        },
        {
            "nombre_programa": f"Tecnólogo en Producción Agropecuaria ({base_nombre})",
            "codigo_programa": f"{prefijo}-AGRO-03",
        },
    ]


def subir_programas_nivel_nacional(usuario):
    """Permite subir un programa manual o simular carga masiva desde un archivo .xlsx, exigiendo código."""
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return

    try:
        id_direccion = _extraer_id_usuario(usuario)

        print("\n=== SUBIR PROGRAMAS A NIVEL NACIONAL ===")
        print("1) Subir un programa manualmente")
        print("2) Simular carga masiva desde archivo (.xlsx)")
        modo = input("Seleccione el modo: ").strip()

        programas_a_subir: list[dict] = []

        if modo == "1":
            nombre_prog = _pedir_campo("Nombre del programa tecnólogo: ")
            codigo_prog = _pedir_campo("Código del programa: ").upper()
            programas_a_subir.append({
                "nombre_programa": nombre_prog,
                "codigo_programa": codigo_prog,
            })

        elif modo == "2":
            while True:
                ruta_xlsx = _pedir_campo("Ruta o nombre del archivo Excel (.xlsx): ")
                if ruta_xlsx.lower().endswith(".xlsx"):
                    break
                print("\nEl archivo debe tener extensión .xlsx (ejemplo: programas_nacionales.xlsx).")

            programas_simulados = _simular_programas_desde_xlsx(ruta_xlsx)
            print(f"\nLectura '{ruta_xlsx}' completada ({len(programas_simulados)} programas detectados):")
            for idx, prog in enumerate(programas_simulados, start=1):
                print(f"  {idx}. {prog['nombre_programa']} | Código sugerido: {prog['codigo_programa']}")

            personalizar = input(
                "\n¿Desea ingresar/modificar los códigos de cada programa antes de cargar? (s/n): "
            ).strip().lower()

            for idx, prog in enumerate(programas_simulados, start=1):
                if personalizar == "s":
                    cod_ingresado = input(
                        f"Código para [{idx}] {prog['nombre_programa']} (Enter para '{prog['codigo_programa']}'): "
                    ).strip().upper()
                    codigo_final = cod_ingresado or prog["codigo_programa"]
                else:
                    codigo_final = prog["codigo_programa"]

                programas_a_subir.append({
                    "nombre_programa": prog["nombre_programa"],
                    "codigo_programa": codigo_final,
                })

            confirmar = input("\n¿Desea cargar estos programas al catálogo nacional? (s/n): ").strip().lower()
            if confirmar != "s":
                print("\nCarga masiva cancelada.")
                return
        else:
            print("\nModo no válido.")
            return

        for item in programas_a_subir:
            cursor.execute(
                """
                INSERT INTO programas (id_direccion_fk, nombre_programa, codigo_programa)
                VALUES (%s, %s, %s)
                """,
                (id_direccion, item["nombre_programa"], item["codigo_programa"]),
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
        try:
            cursor.execute(
                """
                SELECT id_programac, id_direccion_fk, nombre_programa, codigo_programa
                FROM programas
                ORDER BY id_programac DESC
                """
            )
            programas = cursor.fetchall()
            tiene_codigo = True
        except Exception:
            cursor.execute(
                """
                SELECT id_programac, id_direccion_fk, nombre_programa
                FROM programas
                ORDER BY id_programac DESC
                """
            )
            programas = cursor.fetchall()
            tiene_codigo = False

        print("\n=== PROGRAMAS EXISTENTES (CATÁLOGO NACIONAL) ===")
        if not programas:
            print("No hay programas cargados todavía.")
            return

        for idx, prog in enumerate(programas, start=1):
            id_prog = prog["id_programac"] if isinstance(prog, dict) else prog[0]
            id_dir = prog["id_direccion_fk"] if isinstance(prog, dict) else prog[1]
            nombre = prog["nombre_programa"] if isinstance(prog, dict) else prog[2]
            if tiene_codigo:
                codigo = prog["codigo_programa"] if isinstance(prog, dict) else (prog[3] if len(prog) > 3 else None)
            else:
                codigo = None
            cod_txt = f" | Código: {codigo or 'Sin código'}"
            print(f"{idx}. [ID: {id_prog}]{cod_txt} {nombre} (Dir. ID: {id_dir or 'N/A'})")

    except Exception as e:
        print(f"\nError al consultar programas existentes: {e}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()


def actualizar_programa_nivel_nacional(usuario=None):
    """
    Permite a Dirección Nacional actualizar un programa existente.
    Al actualizarlo, cambia obligatoriamente su `codigo_programa` por uno nuevo.
    """
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return

    try:
        cursor.execute(
            """
            SELECT id_programac, id_direccion_fk, nombre_programa, codigo_programa
            FROM programas
            ORDER BY id_programac DESC
            """
        )
        programas = cursor.fetchall()

        print("\n=== ACTUALIZAR PROGRAMA (DIRECCIÓN NACIONAL) ===")
        if not programas:
            print("No hay programas registrados para actualizar.")
            return

        for idx, prog in enumerate(programas, start=1):
            id_prog = prog["id_programac"] if isinstance(prog, dict) else prog[0]
            nombre = prog["nombre_programa"] if isinstance(prog, dict) else prog[2]
            codigo = prog["codigo_programa"] if isinstance(prog, dict) else (prog[3] if len(prog) > 3 else None)
            print(f"  {idx}) [Código actual: {codigo or 'N/A'}] {nombre} (ID: {id_prog})")
        print("  0) Cancelar")

        sel = input("\nElige el número del programa a actualizar (o '0' para cancelar): ").strip()
        if sel == "0" or sel.lower() in ("volver", "cancelar", "atras", "atrás"):
            print("\nActualización cancelada.")
            return

        if not sel.isdigit() or not (1 <= int(sel) <= len(programas)):
            print("\nSelección no válida.")
            return

        elegido = programas[int(sel) - 1]
        id_prog = elegido["id_programac"] if isinstance(elegido, dict) else elegido[0]
        nombre_actual = elegido["nombre_programa"] if isinstance(elegido, dict) else elegido[2]
        codigo_actual = elegido["codigo_programa"] if isinstance(elegido, dict) else (elegido[3] if len(elegido) > 3 else None)

        print(f"\nPrograma seleccionado: {nombre_actual}")
        print(f"Código anterior: {codigo_actual or 'Sin código'}")

        nuevo_nombre = input("Nuevo nombre del programa (Enter para conservar el actual): ").strip()
        nombre_final = nuevo_nombre if nuevo_nombre else nombre_actual

        codigo_sugerido = _generar_nuevo_codigo_programa(codigo_actual, id_prog)
        while True:
            nuevo_codigo = input(
                f"Nuevo código de programa (Enter para asignar automático '{codigo_sugerido}'): "
            ).strip().upper()
            codigo_final = nuevo_codigo if nuevo_codigo else codigo_sugerido

            if codigo_actual and codigo_final == str(codigo_actual).strip().upper():
                print(
                    "\nAl actualizar el programa debe asignarse un código diferente al anterior "
                    f"('{codigo_actual}'). Ingresa otro código o presiona Enter para usar '{codigo_sugerido}'."
                )
                continue
            break

        id_dir_sesion = _extraer_id_usuario(usuario)
        if id_dir_sesion is not None:
            cursor.execute(
                """
                UPDATE programas
                SET nombre_programa = %s,
                    codigo_programa = %s,
                    id_direccion_fk = %s
                WHERE id_programac = %s
                """,
                (nombre_final, codigo_final, id_dir_sesion, id_prog),
            )
        else:
            cursor.execute(
                """
                UPDATE programas
                SET nombre_programa = %s,
                    codigo_programa = %s
                WHERE id_programac = %s
                """,
                (nombre_final, codigo_final, id_prog),
            )

        db.commit()
        print("\n[OK] Programa actualizado correctamente:")
        print(f"  Nombre         : {nombre_final}")
        print(f"  Código anterior: {codigo_actual or 'N/A'}")
        print(f"  Código nuevo   : {codigo_final}")

    except Exception as e:
        db.rollback()
        print(f"\nError al actualizar programa: {e}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()