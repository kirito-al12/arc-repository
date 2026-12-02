from datetime import date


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


def iniciar_autoevaluacion(usuario):
    """Inicia un proceso de autoevaluación para un programa/registro calificado."""
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return None

    try:
        cursor.execute(
            """
            SELECT
                rc.id_registro,
                rc.codigo_registro,
                p.id_programa,
                p.nombre_programa,
                c.nombre_centro
            FROM registros_calificados rc
            INNER JOIN programas p ON rc.id_programa = p.id_programa
            INNER JOIN centros c ON p.id_centro = c.id_centro
            ORDER BY c.nombre_centro, p.nombre_programa
            """
        )
        registros = cursor.fetchall()

        if not registros:
            print("\nNo hay registros calificados disponibles para iniciar autoevaluación.")
            return None

        print("\n=== INICIAR AUTOEVALUACIÓN (PROGRAMAS TECNÓLOGOS) ===")
        for idx, reg in enumerate(registros, start=1):
            cod = reg["codigo_registro"] if isinstance(reg, dict) else reg[1]
            prog = reg["nombre_programa"] if isinstance(reg, dict) else reg[3]
            centro = reg["nombre_centro"] if isinstance(reg, dict) else reg[4]
            print(f"{idx}. {prog} - {centro} (RC: {cod})")

        opcion = input("\nSeleccione el programa para autoevaluar (número): ").strip()
        if not opcion.isdigit() or not (1 <= int(opcion) <= len(registros)):
            print("\nSelección inválida.")
            return None

        elegido = registros[int(opcion) - 1]
        id_registro = elegido["id_registro"] if isinstance(elegido, dict) else elegido[0]
        cod_rc = elegido["codigo_registro"] if isinstance(elegido, dict) else elegido[1]
        nombre_prog = elegido["nombre_programa"] if isinstance(elegido, dict) else elegido[3]
        id_usuario = usuario[0] if isinstance(usuario, (tuple, list)) else usuario

        fecha_inicio_auto = date.today()
        print(f"\nAutoevaluación iniciada para '{nombre_prog}' (RC: {cod_rc}) el {fecha_inicio_auto}.")

        # Si ya creaste la tabla autoevaluaciones, descomenta y ajusta este INSERT:
        # cursor.execute(
        #     """
        #     INSERT INTO autoevaluaciones (id_registro, id_usuario_creador, fecha_inicio, estado)
        #     VALUES (%s, %s, %s, 'en_proceso')
        #     """,
        #     (id_registro, id_usuario, fecha_inicio_auto),
        # )
        # db.commit()
        # id_autoevaluacion = cursor.lastrowid

        return {
            "id_registro": id_registro,
            "codigo_registro": cod_rc,
            "programa": nombre_prog,
            "fecha_inicio": fecha_inicio_auto,
            "creado_por": id_usuario,
        }

    except Exception as e:
        print(f"\nError al iniciar autoevaluación: {e}")
        return None
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()