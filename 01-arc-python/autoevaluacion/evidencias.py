from usuarios.sobras import pedir_campo
from usuarios.conexion import conectar


EXTENSIONES_SIMULADAS = (
    ".xlsx", ".xls", ".pdf", ".png", ".jpg", ".jpeg", ".webp", ".docx", ".doc", ".csv"
)

CARGOS_POR_FICHA = {"aprendiz", "egresado"}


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


def _leer(fila, clave, idx):
    return fila[clave] if isinstance(fila, dict) else fila[idx]


def _extraer_codigo_evidencia(nombre_evidencia: str) -> str:
    if not nombre_evidencia:
        return ""
    return nombre_evidencia.split("-", 1)[0].strip()


def _pedir_o_volver(mensaje: str) -> str | None:
    """Usa `pedir_campo` pero permite escribir '0' o 'volver' para retroceder."""
    while True:
        valor = pedir_campo(mensaje).strip()
        if valor == "0" or valor.lower() in ("volver", "atras", "atrás"):
            return None
        return valor


def _simular_archivo_evidencia() -> str | None:
    """Simula la subida de archivo (.xlsx, .pdf, .img/.png/.jpg, etc.) con retroceso '0'."""
    print("\n--- Simulación de carga de archivo documental ---")
    print("Formatos soportados: .xlsx, .pdf, .png, .jpg, .jpeg, .docx, .csv, etc. ('0' para retroceder)")

    while True:
        archivo = _pedir_o_volver("Nombre o ruta del archivo (ej. evidencia_1111.pdf o datos.xlsx): ")
        if archivo is None:
            return None

        lower = archivo.lower()
        if lower.endswith(EXTENSIONES_SIMULADAS) or ".img" in lower:
            print(f"[OK] Archivo simulado cargado: '{archivo}'")
            return archivo

        print("\nExtensión no válida en la simulación. Usa por ejemplo .xlsx, .pdf, .png, .jpg o .docx (o '0' para retroceder).")


def _mostrar_lista_roles(roles: list[str], codigo_evid: str):
    print(f"\n=== ROLES PARA EVIDENCIA {codigo_evid} ===")
    if not roles:
        print("  (Sin cargos agregados aún — usa la opción 1 para agregar)")
        return
    for i, rol in enumerate(roles, start=1):
        extra = "  [Ficha]" if rol.lower() in CARGOS_POR_FICHA else ""
        print(f"  {i}) {rol}{extra}")


def _obtener_cargos_evaluadores_bd(cursor) -> list[dict]:
    """
    Consulta los cargos existentes en la tabla `cargos` que corresponden a evaluadores.
    """
    if not cursor:
        return []

    consultas = [
        """
        SELECT id_rol, nombre_rol
        FROM cargos
        WHERE LOWER(COALESCE(nombre_rol, '')) NOT LIKE '%direccion%'
          AND LOWER(COALESCE(nombre_rol, '')) NOT LIKE '%administrador%'
        ORDER BY id_rol
        """,
        "SELECT id_rol, nombre_rol FROM cargos ORDER BY id_rol",
        "SELECT * FROM cargos",
    ]

    for sql in consultas:
        try:
            cursor.execute(sql)
            filas = cursor.fetchall()
            resultado = []
            for fila in filas:
                if isinstance(fila, dict):
                    cid = fila.get("id_rol") or fila.get("id") or next(iter(fila.values()), None)
                    nombre = (
                        fila.get("nombre_rol")
                        or fila.get("nombre")
                        or fila.get("rol")
                        or fila.get("descripcion")
                    )
                    if nombre is None:
                        vals = [v for v in fila.values() if isinstance(v, str)]
                        nombre = vals[0] if vals else str(cid)
                else:
                    cid = fila[0]
                    nombre = fila[1] if len(fila) > 1 else str(fila[0])

                if nombre:
                    resultado.append({"id_cargo": cid, "nombre_cargo": str(nombre).strip()})
            if resultado:
                return resultado
        except Exception:
            continue

    return []


def _seleccionar_cargo_evaluador_por_numero(cursor, titulo: str = "CARGOS EVALUADORES DISPONIBLES") -> str | None:
    """Lista los cargos evaluadores existentes en la BD y obliga a elegir por número (o '0' para retroceder)."""
    cargos_bd = _obtener_cargos_evaluadores_bd(cursor)

    if not cargos_bd:
        print("\nNo hay cargos evaluadores registrados en la tabla `cargos`.")
        input("Presiona Enter para retroceder...")
        return None

    while True:
        print(f"\n=== {titulo} ===")
        for idx, c in enumerate(cargos_bd, start=1):
            extra = "  [Ficha]" if c["nombre_cargo"].lower() in CARGOS_POR_FICHA else ""
            print(f"  {idx}) {c['nombre_cargo']}{extra}")
        print("  0) Retroceder")

        opcion = input("\nElige el número del cargo (o '0' para retroceder): ").strip()
        if opcion == "0" or opcion.lower() in ("volver", "atras", "atrás"):
            return None

        if opcion.isdigit() and 1 <= int(opcion) <= len(cargos_bd):
            return cargos_bd[int(opcion) - 1]["nombre_cargo"]

        print("\nOpción no válida. Escribe solo el número del cargo o '0' para retroceder.")


def _obtener_o_crear_evaluacion_activa(cursor):
    """
    Busca una evaluación abierta/en_proceso. Si no hay ninguna, toma la última
    registrada o intenta crear una por defecto para no perder las asignaciones.
    """
    try:
        cursor.execute(
            """
            SELECT id_evaluacion, nombre_evaluacion
            FROM evaluaciones
            WHERE estado != 'cerrada'
            ORDER BY id_evaluacion DESC
            LIMIT 1
            """
        )
        fila = cursor.fetchone()
        if fila:
            return _leer(fila, "id_evaluacion", 0), _leer(fila, "nombre_evaluacion", 1)

        cursor.execute("SELECT id_evaluacion, nombre_evaluacion FROM evaluaciones ORDER BY id_evaluacion DESC LIMIT 1")
        fila = cursor.fetchone()
        if fila:
            return _leer(fila, "id_evaluacion", 0), _leer(fila, "nombre_evaluacion", 1)

        cursor.execute("SELECT * FROM registrocalificado LIMIT 1")
        rc = cursor.fetchone()
        if rc:
            id_rc = _leer(rc, "id_registrocalificado", 0)
            cursor.execute(
                """
                INSERT INTO evaluaciones (id_registrocalificado_fk, nombre_evaluacion, estado)
                VALUES (%s, 'Autoevaluación Inicial', 'abierta')
                """,
                (id_rc,),
            )
            return cursor.lastrowid, "Autoevaluación Inicial"
    except Exception as e:
        print(f"[Aviso evaluación] {e}")

    return None, None


def _buscar_usuarios_por_cargo(cursor, cargo_nombre: str) -> list[dict]:
    """Carga únicamente los usuarios registrados en BD que tengan el cargo indicado."""
    if not cursor:
        return []

    try:
        cursor.execute(
            """
            SELECT u.id, u.nombre, u.email, c.nombre_rol
            FROM usuarios u
            INNER JOIN cargos c ON u.idcargo_fk = c.id_rol
            WHERE LOWER(TRIM(c.nombre_rol)) = LOWER(TRIM(%s))
               OR LOWER(c.nombre_rol) LIKE %s
            ORDER BY u.nombre
            """,
            (cargo_nombre, f"%{cargo_nombre.lower()}%"),
        )
        filas = cursor.fetchall()
        usuarios = []
        for f in filas:
            uid = _leer(f, "id", 0)
            nom = _leer(f, "nombre", 1)
            usuarios.append({"id_usuario": uid, "nombre": nom})
        return usuarios
    except Exception:
        return []


def _solicitar_cargos_asignados(cursor=None, id_evaluacion=None, id_evidencia=None, codigo_evid="") -> list[dict] | None:
    """
    Permite agregar, quitar o reemplazar roles evaluadores (eligiendo por número desde BD)
    y luego selecciona por número entre los usuarios que tienen ese rol en BD.
    No pide nombre manual ni área.
    """
    roles: list[str] = []

    while True:
        _mostrar_lista_roles(roles, codigo_evid or str(id_evidencia or "Nueva"))
        print("\nGestión de  evaluadores:")
        print("  1) Agregar cargo")
        print("  2) Quitar cargo")
        print("  3) Reemplazar cargo")
        print("  4) Confirmar cargos y asignar evaluadores")
        print("  0) Retroceder")

        op = _pedir_o_volver("Elige una opción: ")
        if op is None:
            return None

        if op == "1":
            nuevo = _seleccionar_cargo_evaluador_por_numero(cursor, "AGREGAR CARGO EVALUADOR")
            if nuevo is not None:
                roles.append(nuevo)
                print(f"[OK] Cargo '{nuevo}' agregado.")

        elif op == "2":
            if not roles:
                print("\nNo hay cargos para quitar.")
                continue
            idx_q = _pedir_o_volver("Número del cargo a quitar (o '0' para retroceder): ")
            if idx_q is None:
                continue
            if idx_q.isdigit() and 1 <= int(idx_q) <= len(roles):
                quitado = roles.pop(int(idx_q) - 1)
                print(f"[OK] Rol '{quitado}' eliminado.")
            else:
                print("\nNúmero no válido.")

        elif op == "3":
            if not roles:
                print("\nNo hay cargos para reemplazar.")
                continue
            idx_r = _pedir_o_volver("Número del cargo a reemplazar (o '0' para retroceder): ")
            if idx_r is None:
                continue
            if not idx_r.isdigit() or not (1 <= int(idx_r) <= len(roles)):
                print("\nNúmero no válido.")
                continue
            pos = int(idx_r) - 1
            reemplazo = _seleccionar_cargo_evaluador_por_numero(
                cursor, f"REEMPLAZAR '{roles[pos]}' POR CARGO EVALUADOR"
            )
            if reemplazo is not None:
                anterior = roles[pos]
                roles[pos] = reemplazo
                print(f"[OK] '{anterior}' reemplazado por '{reemplazo}'.")

        elif op == "4":
            if not roles:
                print("\nDebes agregar al menos 1 cargo para continuar.")
                continue
            break
        else:
            print("\nOpción no válida.")

    asignaciones = []

    for cargo in roles:
        usuarios = _buscar_usuarios_por_cargo(cursor, cargo)

        if not usuarios:
            print(f"\nNo hay usuarios registrados en BD con el cargo '{cargo}'.")
            seguir = input("¿Deseas omitir este cargo o escribir '0' para retroceder? (Enter para omitir / 0 para retroceder): ").strip()
            if seguir == "0":
                return None
            continue

        while True:
            print(f"\n=== USUARIOS CON EL CARGO '{cargo}' ===")
            for idx, u in enumerate(usuarios, start=1):
                print(f"  {idx}) {u['nombre']}")
            print("  0) Retroceder")

            sel_u = input("\nSeleccione el número del evaluador (o '0' para retroceder): ").strip()
            if sel_u == "0" or sel_u.lower() in ("volver", "atras", "atrás"):
                return None

            if sel_u.isdigit() and 1 <= int(sel_u) <= len(usuarios):
                u_sel = usuarios[int(sel_u) - 1]
                id_usuario_elegido = u_sel["id_usuario"]
                nombre_evaluador = u_sel["nombre"]
                break

            print("\nSelección no válida. Elige un número de la lista o '0' para retroceder.")

        numero_ficha = None
        if cargo.lower() in CARGOS_POR_FICHA:
            numero_ficha = _pedir_o_volver(f"Número de ficha para {cargo} ({nombre_evaluador}): ")
            if numero_ficha is None:
                return None

        if cursor and id_evidencia is not None and id_usuario_elegido is not None:
            if id_evaluacion is None:
                print(f"[Aviso] No hay evaluación en 'evaluaciones' para vincular la asignación de {nombre_evaluador}.")
            else:
                try:
                    cursor.execute(
                        """
                        INSERT INTO asignaciones_evaluacion (
                            id_evaluacion_fk, id_evidencia_fk, id_usuario_fk,
                            numero_ficha, estado_asignacion
                        )
                        VALUES (%s, %s, %s, %s, 'pendiente')
                        ON DUPLICATE KEY UPDATE
                            numero_ficha = VALUES(numero_ficha),
                            estado_asignacion = 'pendiente'
                        """,
                        (id_evaluacion, id_evidencia, id_usuario_elegido, numero_ficha),
                    )
                    print(
                        f"  [BD] Asignación guardada (eval={id_evaluacion}, evid={id_evidencia}, "
                        f"user={id_usuario_elegido}, filas={cursor.rowcount})"
                    )
                except Exception as e:
                    print(f"[ERROR SQL al guardar asignación de {nombre_evaluador}]: {e}")
        else:
            print(
                f"[Aviso] Faltan datos para guardar en BD "
                f"(id_evaluacion={id_evaluacion}, id_evidencia={id_evidencia}, id_usuario={id_usuario_elegido})"
            )

        asignaciones.append({
            "cargo": cargo,
            "evaluador": nombre_evaluador,
            "id_usuario": id_usuario_elegido,
            "numero_ficha": numero_ficha,
            "calificacion": None,
        })
        extra_info = f" | Ficha: {numero_ficha}" if numero_ficha else ""
        print(f"  -> Asignado: {nombre_evaluador} ({cargo}){extra_info}")

    return asignaciones


def registrar_evidencia_documental(evidencias_guardadas: list | None = None):
    """Filtra por condición, muestra evidencias, simula carga de archivo y gestiona cargos."""
    if evidencias_guardadas is None:
        evidencias_guardadas = []

    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return None

    ctx_eval = _obtener_contexto_evaluacion(cursor)
    if ctx_eval is None:
        cursor.close()
        db.close()
        return None

    _imprimir_banner_contexto(ctx_eval)
    id_eval = ctx_eval["id_evaluacion"]

    try:
        while True:
            cursor.execute("SELECT id_condicion, nombre_condicion FROM condiciones ORDER BY id_condicion")
            condiciones = cursor.fetchall()

            if not condiciones:
                print("\nNo hay condiciones registradas.")
                return None

            print("\n=== CARGA DE EVIDENCIA DOCUMENTAL (FILTRO POR CONDICIÓN) ===")
            for idx, cond in enumerate(condiciones, start=1):
                print(f"{idx}) {_leer(cond, 'nombre_condicion', 1)}")
            print("0) Retroceder")

            op_cond = input("\nElige una condición (o '0' para retroceder): ").strip()
            if op_cond == "0" or op_cond.lower() in ("volver", "atras", "atrás"):
                print("\nRetrocediendo...")
                return None

            if not op_cond.isdigit() or not (1 <= int(op_cond) <= len(condiciones)):
                print("\nOpción de condición no válida.")
                continue

            cond_sel = condiciones[int(op_cond) - 1]
            id_cond = _leer(cond_sel, "id_condicion", 0)
            nom_cond = _leer(cond_sel, "nombre_condicion", 1)

            while True:
                cursor.execute(
                    """
                    SELECT id_evidencia, nombre_evidencia
                    FROM evidencias
                    WHERE id_condicion_fk = %s
                    ORDER BY id_evidencia
                    """,
                    (id_cond,),
                )
                evidencias = cursor.fetchall()

                print(f"\n=== EVIDENCIAS DE: {nom_cond} ===")
                if not evidencias:
                    print("No hay evidencias en esta condición.")
                    input("Presiona Enter para retroceder...")
                    break

                for idx, ev in enumerate(evidencias, start=1):
                    ev_nom = _leer(ev, "nombre_evidencia", 1)
                    resumen = ev_nom if len(ev_nom) <= 115 else ev_nom[:112] + "..."
                    print(f"{idx}) {resumen}")
                print("0) Retroceder a condiciones")

                op_ev = input("\nSelecciona una evidencia (o '0' para retroceder): ").strip()
                if op_ev == "0" or op_ev.lower() in ("volver", "atras", "atrás"):
                    break

                if not op_ev.isdigit() or not (1 <= int(op_ev) <= len(evidencias)):
                    print("\nEvidencia no válida.")
                    continue

                ev_sel = evidencias[int(op_ev) - 1]
                id_ev = _leer(ev_sel, "id_evidencia", 0)
                nom_ev = _leer(ev_sel, "nombre_evidencia", 1)
                cod_ev = _extraer_codigo_evidencia(nom_ev)

                archivo_simulado = _simular_archivo_evidencia()
                if archivo_simulado is None:
                    continue

                cargos = _solicitar_cargos_asignados(cursor, id_eval, id_ev, cod_ev)
                if cargos is None:
                    continue

                db.commit()

                evidencia = {
                    "id_evidencia": id_ev,
                    "codigo": cod_ev or nom_ev,
                    "condicion": nom_cond,
                    "archivo": archivo_simulado,
                    "cargos_asignados": cargos,
                }
                evidencias_guardadas.append(evidencia)

                print(f"\nEvidencia '{evidencia['codigo']}' registrada con {len(cargos)} cargos asignados.")
                return evidencia

    except Exception as e:
        db.rollback()
        print(f"\nError al registrar evidencia documental: {e}")
        return None
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()

def _elegir_numero(opciones: list[str], titulo: str, pregunta: str) -> int | None:
    """Muestra una lista numerada y devuelve el índice elegido (None si retrocede)."""
    while True:
        print(f"\n=== {titulo} ===")
        for i, texto in enumerate(opciones, start=1):
            print(f"  {i}) {texto}")
        print("  0) Retroceder")

        sel = input(f"\n{pregunta} (o '0' para retroceder): ").strip()
        if sel == "0" or sel.lower() in ("volver", "atras", "atrás"):
            return None
        if sel.isdigit() and 1 <= int(sel) <= len(opciones):
            return int(sel) - 1
        print("\nSelección no válida.")


def _obtener_contexto_evaluacion(cursor) -> dict | None:
    """
    Paso previo a la carga de evidencias:
    1) elegir el centro, 2) elegir el programa de ese centro (se muestra su
    código de registro calificado) y 3) ubicar/crear la autoevaluación de ese RC.
    """
    if not cursor:
        return None

    try:
        # 1. Centro
        cursor.execute("SELECT id_centro, nombre_centro FROM centrossena ORDER BY nombre_centro")
        centros = cursor.fetchall()
        if not centros:
            print("\nNo hay centros de formación registrados.")
            return None

        i = _elegir_numero(
            [str(_leer(c, "nombre_centro", 1)) for c in centros],
            "1. SELECCIONA EL CENTRO DE FORMACIÓN",
            "Elige el número del centro",
        )
        if i is None:
            return None
        id_centro = _leer(centros[i], "id_centro", 0)
        nombre_centro = str(_leer(centros[i], "nombre_centro", 1))

        # 2. Programa (con su registro calificado)
        cursor.execute(
            """
            SELECT pc.id_programa, pc.nombre_programa,
                   rc.id_registro, rc.codigo_registro
            FROM programascentros pc
            INNER JOIN registrocalificado rc ON rc.id_programa_fk = pc.id_programa
            WHERE pc.id_centro_fk = %s
            ORDER BY pc.nombre_programa, rc.codigo_registro
            """,
            (id_centro,),
        )
        programas = cursor.fetchall()
        if not programas:
            print(f"\nNo hay programas con registro calificado en {nombre_centro}.")
            input("Presiona Enter para volver...")
            return None

        i = _elegir_numero(
            [
                f"{_leer(p, 'nombre_programa', 1)}  |  RC: {_leer(p, 'codigo_registro', 3)}"
                for p in programas
            ],
            f"2. PROGRAMAS DE {nombre_centro.upper()}",
            "Elige el número del programa",
        )
        if i is None:
            return None
        prog = programas[i]
        id_rc = _leer(prog, "id_registrocalificado", 2)
        nombre_prog = str(_leer(prog, "nombre_programa", 1))
        codigo_rc = str(_leer(prog, "codigo_registro", 3))

        # 3. Autoevaluación de ese registro calificado (se crea si no existe)
        cursor.execute(
            """
            SELECT id_evaluacion, estado
            FROM evaluaciones
            WHERE id_registrocalificado_fk = %s
              AND COALESCE(estado, 'abierta') != 'cerrada'
            ORDER BY id_evaluacion DESC
            LIMIT 1
            """,
            (id_rc,),
        )
        fila = cursor.fetchone()
        if fila:
            id_eval = _leer(fila, "id_evaluacion", 0)
            estado = _leer(fila, "estado", 1) or "abierta"
        else:
            cursor.execute(
                """
                INSERT INTO evaluaciones (id_registrocalificado_fk, nombre_evaluacion, estado)
                VALUES (%s, %s, 'abierta')
                """,
                (id_rc, "Autoevaluación"),
            )
            id_eval = cursor.lastrowid
            estado = "abierta"

        return {
            "id_evaluacion": id_eval,
            "estado": estado,
            "id_rc": id_rc,
            "rc_info": codigo_rc,
            "prog_info": nombre_prog,
            "centro_info": nombre_centro,
        }

    except Exception as e:
        print(f"\nError al seleccionar centro/programa: {e}")
        return None


def _imprimir_banner_contexto(ctx: dict | None):
    if not ctx:
        return
    print("\n------------------------------------------------------------")
    print(f"Centro         : {ctx['centro_info']}")
    print(f"Programa       : {ctx['prog_info']}")
    print(f"Registro Cal.  : {ctx['rc_info']}")
    print(f"Autoevaluación : #{ctx['id_evaluacion']} ({ctx['estado']})")
    print("------------------------------------------------------------")