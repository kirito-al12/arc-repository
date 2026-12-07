from datetime import date, datetime
from usuarios.conexion import conectar
from registros_calificados.fechas_alertas import calcular_fechas_registro


def _pedir_campo(mensaje: str) -> str:
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("\nEste campo es obligatorio.")


def _obtener_conexion_y_cursor():
    res = conectar()
    if isinstance(res, (tuple, list)):
        if len(res) >= 2:
            return res[0], res[1]
        if len(res) == 1:
            return res[0], None
    if res is not None and hasattr(res, "cursor"):
        return res, res.cursor(dictionary=True)
    return None, None


def _leer_fila(fila, clave: str, indice: int):
    return fila[clave] if isinstance(fila, dict) else fila[indice]


def anadir_registro_calificado(usuario=None):
    """
    1) Selecciona programa a nivel nacional (`programas`).
    2) Selecciona centro de formación (`centros`).
    3) Asegura/crea la asignación en `programascentros`.
    4) Solicita datos del registro calificado y calcula fechas automáticas.
    """
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return

    try:
        # 1. Programa a nivel nacional
        cursor.execute(
            """
            SELECT id_programac, nombre_programa
            FROM programas
            ORDER BY nombre_programa
            """
        )
        programas = cursor.fetchall()

        if not programas:
            print("\nNo hay programas cargados a nivel nacional. Dirección General debe subirlos primero.")
            return

        print("\n=== 1. PROGRAMAS A NIVEL NACIONAL ===")
        for idx, prog in enumerate(programas, start=1):
            nombre_prog = _leer_fila(prog, "nombre_programa", 1)
            print(f"{idx}. {nombre_prog}")

        op_prog = input("\nSeleccione el programa de formación (número): ").strip()
        if not op_prog.isdigit() or not (1 <= int(op_prog) <= len(programas)):
            print("\nSelección de programa inválida.")
            return

        prog_elegido = programas[int(op_prog) - 1]
        id_programac = _leer_fila(prog_elegido, "id_programac", 0)
        nombre_prog = _leer_fila(prog_elegido, "nombre_programa", 1)

        # 2. Centro de formación
        cursor.execute(
            """
            SELECT id_centro, nombre_centro
            FROM centrossena
            ORDER BY nombre_centro
            """
        )
        centros = cursor.fetchall()

        if not centros:
            print("\nNo hay centros de formación disponibles.")
            return

        print("\n=== 2. CENTROS DE FORMACIÓN ===")
        for idx, centro in enumerate(centros, start=1):
            nombre_centro = _leer_fila(centro, "nombre_centro", 1)
            print(f"{idx}. {nombre_centro}")

        op_centro = input("\nSeleccione el centro de formación al que pertenecerá (número): ").strip()
        if not op_centro.isdigit() or not (1 <= int(op_centro) <= len(centros)):
            print("\nSelección de centro inválida.")
            return

        centro_elegido = centros[int(op_centro) - 1]
        id_centro = _leer_fila(centro_elegido, "id_centro", 0)
        nombre_centro = _leer_fila(centro_elegido, "nombre_centro", 1)

        # 3. Verificar o crear asignación en `programascentros`
        cursor.execute(
            """
            SELECT id_programa, codigo_programa
            FROM programascentros
            WHERE id_centro_fk = %s AND id_programac_fk = %s
            LIMIT 1
            """,
            (id_centro, id_programac),
        )
        vinculo = cursor.fetchone()

        if vinculo:
            id_programa_centro = _leer_fila(vinculo, "id_programa", 0)
            codigo_prog_existente = _leer_fila(vinculo, "codigo_programa", 1)
        else:
            codigo_prog_input = _pedir_campo("Código del programa en el centro: ")
            cursor.execute(
                """
                INSERT INTO programascentros (
                    id_centro_fk, id_programac_fk, nombre_programa, codigo_programa, estado

                )
                VALUES (%s, %s, %s, %s, 'activo')
                """,
                (id_centro, id_programac, nombre_prog[:50], codigo_prog_input[:50]),
            )
            id_programa_centro = cursor.lastrowid
            codigo_prog_existente = codigo_prog_input

        # 4. Datos del registro calificado
        print(f"\n=== 3. REGISTRO CALIFICADO ({nombre_prog} - {nombre_centro}) ===")
        codigo_registro = _pedir_campo("Código del registro calificado: ")

        while True:
            texto_fecha = _pedir_campo("Fecha de inicio del registro calificado (AAAA-MM-DD): ")
            try:
                fecha_inicio = date.fromisoformat(texto_fecha)
                break
            except ValueError:
                print("\nFormato de fecha inválido. Use AAAA-MM-DD (ej. 2025-05-10).")

        fechas = calcular_fechas_registro(fecha_inicio)

        cursor.execute(
            """
            INSERT INTO registrocalificado (
                id_programa_fk, codigo_registro, fecha_inicio, fecha_fin, estado_registro
            )
            VALUES (%s, %s, %s, %s, 'vigente')
            """,
            (id_programa_centro, codigo_registro, fechas["fecha_inicio"], fechas["fecha_fin"]),
        )

        db.commit()

        print("\n=== RESUMEN DEL REGISTRO CALIFICADO ===")
        print(f"Programa nacional:       {nombre_prog}")
        print(f"Centro de formación:     {nombre_centro} (ID vínculo: {id_programa_centro})")
        print(f"Código programa centro:  {codigo_prog_existente or 'N/A'}")
        print(f"Código registro RC:      {codigo_registro}")
        print(f"Fecha de inicio:         {fechas['fecha_inicio']}")
        print(f"Fecha de fin (7 años):   {fechas['fecha_fin']}")
        print(f"Ciclos evaluación (2a):  {', '.join(str(f) for f in fechas['fechas_evaluacion'])}")
        print(f"Próxima evaluación:      {fechas['proxima_evaluacion'] or 'Ciclos completados'}")
        print(f"Aviso renovación:        {fechas['fecha_aviso_renovacion']} (1 año y 1 día antes)")
        if fechas["debe_avisar_renovacion"]:
            print("[ALERTA] El aviso de renovación ya se encuentra activo a la fecha actual.")

    except Exception as e:
        db.rollback()
        print(f"\nError al añadir el registro calificado: {e}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()