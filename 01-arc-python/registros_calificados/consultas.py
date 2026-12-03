from datetime import date, datetime
from usuarios.conexion import conectar
from registros_calificados.fechas_alertas import calcular_fechas_registro


def _a_fecha(valor) -> date:
    if isinstance(valor, date) and not isinstance(valor, datetime):
        return valor
    if isinstance(valor, datetime):
        return valor.date()
    return datetime.strptime(str(valor)[:10], "%Y-%m-%d").date()


def _obtener_conexion_y_cursor():
    """Adapta conectar() tanto si devuelve (db, cursor) o lista como si devuelve conexión directa."""
    res = conectar()
    if isinstance(res, (tuple, list)):
        if len(res) >= 2:
            return res[0], res[1]
        if len(res) == 1:
            return res[0], None
        return None, None
    if res is not None and hasattr(res, "cursor"):
        return res, res.cursor(dictionary=True)
    return None, None

def consultar_centros():
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return []

    try:
        cursor.execute(
           "SELECT id_centro AS id_centro, nombre_centro AS nombre_centro "
               "FROM centrossena ORDER BY nombre_centro"
        )
        centros = cursor.fetchall()
        return centros
    except Exception as e:
        print(f"\nError al consultar centros: {e}")
        return []
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()


def consultar_programas_por_centro():
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        return

    try:
        # 1. Consultar centros
        cursor.execute(
            "SELECT id_centro AS id_centro, nombre_centro AS nombre_centro "
            "FROM centrossena ORDER BY nombre_centro"
        )
        centros = cursor.fetchall()

        if not centros:
            print("\nNo hay centros registrados.")
            return

        print("\n=== CENTROS DE FORMACIÓN ===")
        for idx, centro in enumerate(centros, start=1):
            nombre = centro["nombre_centro"] if isinstance(centro, dict) else centro[1]
            print(f"{idx}. {nombre}")

        opcion_centro = input("\nSeleccione un centro (número): ").strip()
        if not opcion_centro.isdigit() or not (1 <= int(opcion_centro) <= len(centros)):
            print("Selección de centro inválida.")
            return

        centro_elegido = centros[int(opcion_centro) - 1]
        id_centro = centro_elegido["id_centro"] if isinstance(centro_elegido, dict) else centro_elegido[0]
        nombre_centro = centro_elegido["nombre_centro"] if isinstance(centro_elegido, dict) else centro_elegido[1]

        # 2. Consultar programas del centro seleccionado
        cursor.execute(
            """
            SELECT
                p.id_programa      AS id_programa,
                p.nombre_programa  AS nombre_programa,
                rc.codigo_registro AS codigo_registro,
                rc.fecha_inicio    AS fecha_inicio
            FROM programascentros p
            INNER JOIN registrocalificado rc ON p.id_programa = rc.id_programa_fk
            WHERE p.id_centro_fk = %s
            ORDER BY p.nombre_programa
            """,
            (id_centro,),
        )
        programas = cursor.fetchall()

        if not programas:
            print(f"\nNo hay programas con registro calificado en {nombre_centro}.")
            return

        print(f"\n=== PROGRAMAS - {nombre_centro} ===")
        for idx, prog in enumerate(programas, start=1):
            nombre_prog = prog["nombre_programa"] if isinstance(prog, dict) else prog[1]
            cod_rc = prog["codigo_registro"] if isinstance(prog, dict) else prog[2]
            print(f"{idx}. {nombre_prog} (Código RC: {cod_rc})")

        opcion_prog = input("\nSeleccione un programa (número): ").strip()
        if not opcion_prog.isdigit() or not (1 <= int(opcion_prog) <= len(programas)):
            print("Selección de programa inválida.")
            return

        prog_elegido = programas[int(opcion_prog) - 1]
        nombre_prog = prog_elegido["nombre_programa"] if isinstance(prog_elegido, dict) else prog_elegido[1]
        cod_rc = prog_elegido["codigo_registro"] if isinstance(prog_elegido, dict) else prog_elegido[2]
        fecha_raw = prog_elegido["fecha_inicio"] if isinstance(prog_elegido, dict) else prog_elegido[3]

        fecha_inicio = _a_fecha(fecha_raw)
        info = calcular_fechas_registro(fecha_inicio)

        # 3. Mostrar detalle y alertas
        print("\n=== DETALLE DEL REGISTRO CALIFICADO ===")
        print(f"Programa:               {nombre_prog}")
        print(f"Código registro:        {cod_rc}")
        print(f"Fecha de inicio:        {info['fecha_inicio']}")
        print(f"Fecha de fin (7 años):  {info['fecha_fin']}")

        if info["proxima_evaluacion"]:
            print(f"Próxima evaluación:     {info['proxima_evaluacion']} (cada 2.5 años)")
        else:
            print("Próxima evaluación:     Ciclos de evaluación de 2 años completados dentro de la vigencia.")

        if info["debe_avisar_renovacion"]:
            print(
                f"\n[AVISO DE RENOVACIÓN] Debe gestionar la renovación del registro calificado "
                f"(aviso activo desde {info['fecha_aviso_renovacion']}, 1 año y 1 día antes del vencimiento)."
            )
        else:
            print(f"Aviso de renovación:    Se activa el {info['fecha_aviso_renovacion']} (1 año y 1 día antes de vencer).")

    except Exception as e:
        print(f"\nError al consultar programas: {e}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()