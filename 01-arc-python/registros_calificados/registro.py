from datetime import date
import hashlib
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


def _extraer_id_usuario(usuario):
    if isinstance(usuario, dict):
        return usuario.get("id_usuario") or usuario.get("id")
    if isinstance(usuario, (tuple, list)):
        return usuario[0] if usuario else None
    if usuario is not None:
        return getattr(usuario, "id_usuario", None) or getattr(usuario, "id", None)
    return None


def _generar_codigo_nacional_fallback(nombre_programa: str, id_programac) -> str:
    limpio = "".join(ch for ch in str(nombre_programa).upper() if ch.isalnum() or ch.isspace()).strip()
    prefijo = "".join(p[:3] for p in limpio.split()[:3]) or "PRG"
    sufijo = hashlib.sha1(f"{id_programac}-{nombre_programa}".encode("utf-8")).hexdigest()[:4].upper()
    return f"NAC-{prefijo}-{sufijo}"


def _resolver_centro_usuario(cursor, usuario) -> tuple[int | None, str | None]:
    """
    Obtiene (id_centro, nombre_centro) del usuario de Aseguramiento de la Calidad
    sin pedir el centro por consola.
    """
    id_centro = None

    if isinstance(usuario, dict):
        for k, v in usuario.items():
            if "centro" in k.lower() and v is not None:
                id_centro = v
                break
    elif isinstance(usuario, (tuple, list)):
        for item in usuario[1:]:
            if isinstance(item, int):
                id_centro = item
                break
    elif usuario is not None:
        for attr in ("id_centro", "idcentro_fk", "id_centro_fk", "centro_id"):
            val = getattr(usuario, attr, None)
            if val is not None:
                id_centro = val
                break

    id_usuario = _extraer_id_usuario(usuario)

    if id_centro is None and id_usuario is not None and cursor:
        try:
            cursor.execute("SELECT * FROM usuarios LIMIT 1")
            muestra_u = cursor.fetchone()
            if isinstance(muestra_u, dict):
                pk_u = next((c for c in muestra_u.keys() if c.lower() in ("id", "id_usuario")), "id")
                col_centro = next((c for c in muestra_u.keys() if "centro" in c.lower()), None)
                if col_centro:
                    cursor.execute(f"SELECT {col_centro} FROM usuarios WHERE {pk_u} = %s LIMIT 1", (id_usuario,))
                    fila_u = cursor.fetchone()
                    if fila_u:
                        id_centro = fila_u[col_centro] if isinstance(fila_u, dict) else fila_u[0]
        except Exception:
            pass

    if id_centro is None:
        return None, None

    nombre_centro = f"Centro #{id_centro}"
    if cursor:
        try:
            cursor.execute("SELECT id_centro, nombre_centro FROM centrossena WHERE id_centro = %s LIMIT 1", (id_centro,))
            fila_c = cursor.fetchone()
            if fila_c:
                nombre_centro = _leer_fila(fila_c, "nombre_centro", 1)
        except Exception:
            pass

    return int(id_centro), str(nombre_centro)


def anadir_registro_calificado(usuario=None):
    """
    1) Selecciona programa a nivel nacional (`programas`) y toma su `codigo_programa` nacional.
    2) Resuelve automáticamente el centro del usuario de Aseguramiento de la Calidad.
    3) Asegura/crea la asignación en `programascentros` usando el código del programa a nivel nacional.
    4) Solicita datos del registro calificado y calcula fechas automáticas.
    """
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return

    try:
        # 1. Programa a nivel nacional (con su código nacional)
        try:
            cursor.execute(
                """
                SELECT id_programac, nombre_programa, codigo_programa
                FROM programas
                ORDER BY nombre_programa
                """
            )
            programas = cursor.fetchall()
            tiene_col_codigo = True
        except Exception:
            cursor.execute(
                """
                SELECT id_programac, nombre_programa
                FROM programas
                ORDER BY nombre_programa
                """
            )
            programas = cursor.fetchall()
            tiene_col_codigo = False

        if not programas:
            print("\nNo hay programas cargados a nivel nacional. Dirección General debe subirlos primero.")
            return

        print("\n=== 1. PROGRAMAS A NIVEL NACIONAL ===")
        for idx, prog in enumerate(programas, start=1):
            id_p = _leer_fila(prog, "id_programac", 0)
            nombre_p = _leer_fila(prog, "nombre_programa", 1)
            cod_p = _leer_fila(prog, "codigo_programa", 2) if tiene_col_codigo else None
            cod_txt = cod_p or _generar_codigo_nacional_fallback(nombre_p, id_p)
            print(f"{idx}. [{cod_txt}] {nombre_p}")

        op_prog = input("\nSeleccione el programa de formación (número): ").strip()
        if not op_prog.isdigit() or not (1 <= int(op_prog) <= len(programas)):
            print("\nSelección de programa inválida.")
            return

        prog_elegido = programas[int(op_prog) - 1]
        id_programac = _leer_fila(prog_elegido, "id_programac", 0)
        nombre_prog = _leer_fila(prog_elegido, "nombre_programa", 1)
        codigo_prog_nacional = (
            _leer_fila(prog_elegido, "codigo_programa", 2) if tiene_col_codigo else None
        ) or _generar_codigo_nacional_fallback(nombre_prog, id_programac)

        # 2. Centro de formación automático según el usuario
        id_centro, nombre_centro = _resolver_centro_usuario(cursor, usuario)
        if id_centro is None:
            print("\nNo se pudo determinar el centro de formación asociado a tu usuario.")
            return

        print(f"\nCentro de formación asignado automáticamente: {nombre_centro}")
        print(f"Código programa a nivel nacional:         {codigo_prog_nacional}")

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
            codigo_prog_final = _leer_fila(vinculo, "codigo_programa", 1) or codigo_prog_nacional
            if _leer_fila(vinculo, "codigo_programa", 1) != codigo_prog_nacional:
                cursor.execute(
                    """
                    UPDATE programascentros
                    SET codigo_programa = %s
                    WHERE id_programa = %s
                    """,
                    (str(codigo_prog_nacional)[:50], id_programa_centro),
                )
                codigo_prog_final = codigo_prog_nacional
        else:
            cursor.execute(
                """
                INSERT INTO programascentros (
                    id_centro_fk, id_programac_fk, nombre_programa, codigo_programa, estado
                )
                VALUES (%s, %s, %s, %s, 'activo')
                """,
                (id_centro, id_programac, nombre_prog[:50], str(codigo_prog_nacional)[:50]),
            )
            id_programa_centro = cursor.lastrowid
            codigo_prog_final = codigo_prog_nacional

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
        print(f"Programa nacional:        {nombre_prog}")
        print(f"Código programa nacional: {codigo_prog_final}")
        print(f"Centro de formación:      {nombre_centro} (ID vínculo: {id_programa_centro})")
        print(f"Código registro RC:       {codigo_registro}")
        print(f"Fecha de inicio:          {fechas['fecha_inicio']}")
        print(f"Fecha de fin (7 años):    {fechas['fecha_fin']}")
        print(f"Ciclos evaluación (2a):   {', '.join(str(f) for f in fechas['fechas_evaluacion'])}")
        print(f"Próxima evaluación:       {fechas['proxima_evaluacion'] or 'Ciclos completados'}")
        print(f"Aviso renovación:         {fechas['fecha_aviso_renovacion']} (1 año y 1 día antes)")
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