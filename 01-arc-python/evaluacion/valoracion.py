from usuarios.conexion import conectar
from usuarios.sobras import pedir_campo


ESCALA_CUALITATIVA = [
    {"grado": "No se cumple", "min": 0.0, "max": 2.99, "valor_defecto": 2.0},
    {"grado": "Insatisfactoriamente", "min": 3.0, "max": 3.49, "valor_defecto": 3.25},
    {"grado": "Aceptablemente", "min": 3.5, "max": 3.99, "valor_defecto": 3.75},
    {"grado": "Alto grado", "min": 4.0, "max": 4.49, "valor_defecto": 4.25},
    {"grado": "Plenamente", "min": 4.5, "max": 5.0, "valor_defecto": 4.75},
]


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


def _extraer_id_usuario(usuario) -> int | None:
    if isinstance(usuario, dict):
        return usuario.get("id_usuario") or usuario.get("id")
    if isinstance(usuario, (tuple, list)):
        return usuario[0] if usuario else None
    if usuario is not None:
        return getattr(usuario, "id_usuario", None) or getattr(usuario, "id", None)
    return None


def _grado_desde_valor(valor: float) -> str:
    for item in ESCALA_CUALITATIVA:
        if item["min"] <= valor <= item["max"]:
            return item["grado"]
    return "Plenamente" if valor > 5.0 else "No se cumple"


def _solicitar_calificacion_hibrida() -> tuple[float, str] | None:
    """
    Permite calificar de forma Cuantitativa (número directo) o Cualitativa
    (elige grado de cumplimiento y asigna automáticamente el valor cuantitativo).
    Retorna (valor_cuantitativo, grado_cualitativo) o None si cancela.
    """
    while True:
        print("\nTipo de calificación:")
        print("  1) Cuantitativa (ingresar valor numérico)")
        print("  2) Cualitativa (elegir grado de cumplimiento -> asigna número automáticamente)")
        print("  0) Cancelar")

        modo = input("Elige una opción: ").strip()
        if modo == "0" or modo.lower() in ("volver", "atras", "atrás", "cancelar"):
            return None

        if modo == "1":
            while True:
                raw = pedir_campo("Valoración cuantitativa (0.0 a 5.0, o '0' para volver): ").strip()
                if raw == "0":
                    break
                try:
                    val = round(float(raw.replace(",", ".")), 2)
                    if 0.0 <= val <= 5.0:
                        grado = _grado_desde_valor(val)
                        return val, grado
                    print("\nEl valor debe estar entre 0.0 y 5.0.")
                except ValueError:
                    print("\nIngresa un número válido (ej. 4.2).")

        elif modo == "2":
            while True:
                print("\n=== GRADO DE CUMPLIMIENTO ===")
                for idx, item in enumerate(ESCALA_CUALITATIVA, start=1):
                    rango_txt = f"{item['min']:.2f} - {item['max']:.2f}" if idx > 1 else "0.0 - 2.99"
                    print(f"  {idx}) {item['grado']}  [{rango_txt}] -> auto: {item['valor_defecto']}")
                print("  0) Volver al tipo de calificación")

                sel = input("\nElige el grado de cumplimiento: ").strip()
                if sel == "0" or sel.lower() in ("volver", "atras", "atrás"):
                    break

                if not sel.isdigit() or not (1 <= int(sel) <= len(ESCALA_CUALITATIVA)):
                    print("\nOpción no válida.")
                    continue

                elegido = ESCALA_CUALITATIVA[int(sel) - 1]
                valor_auto = round(float(elegido["valor_defecto"]), 2)
                grado_txt = elegido["grado"]

                print(f"\n[AUTO] Grado '{grado_txt}' -> Valor cuantitativo asignado: {valor_auto}")
                ajuste = input(
                    f"Presiona Enter para usar {valor_auto} automáticamente, o escribe otro número dentro de "
                    f"[{elegido['min']} - {elegido['max']}]: "
                ).strip()

                if not ajuste:
                    return valor_auto, grado_txt

                try:
                    val_num = round(float(ajuste.replace(",", ".")), 2)
                    if elegido["min"] <= val_num <= elegido["max"]:
                        return val_num, grado_txt
                    print(
                        f"\nEse número está fuera del rango de '{grado_txt}' "
                        f"({elegido['min']} a {elegido['max']}). Se mantendrá {valor_auto}."
                    )
                    return valor_auto, grado_txt
                except ValueError:
                    print(f"\nEntrada no válida. Se asignará automáticamente {valor_auto}.")
                    return valor_auto, grado_txt

        else:
            print("\nOpción no válida.")


def _recalcular_valoracion_general(cursor, id_evaluacion: int, id_evidencia: int):
    if id_evaluacion is None or id_evidencia is None:
        return
    try:
        cursor.execute(
            """
            INSERT INTO valoraciones_generales (
                id_evaluacion_fk,
                id_evidencia_fk,
                promedio_general,
                porcentaje_general,
                total_evaluadores
            )
            SELECT
                id_evaluacion_fk,
                id_evidencia_fk,
                ROUND(AVG(valoracion_individual), 2),
                ROUND((AVG(valoracion_individual) / 5.0) * 100, 2),
                COUNT(valoracion_individual)
            FROM asignaciones_evaluacion
            WHERE id_evaluacion_fk = %s
              AND id_evidencia_fk = %s
              AND valoracion_individual IS NOT NULL
            GROUP BY id_evaluacion_fk, id_evidencia_fk
            ON DUPLICATE KEY UPDATE
                promedio_general = VALUES(promedio_general),
                porcentaje_general = VALUES(porcentaje_general),
                total_evaluadores = VALUES(total_evaluadores)
            """,
            (id_evaluacion, id_evidencia),
        )
    except Exception as e:
        print(f"[Aviso] No se pudo actualizar valoraciones_generales: {e}")


def gestionar_valoraciones_evaluador(usuario, evidencias_sesion=None):
    """Muestra las asignaciones pendientes del evaluador y permite calificarlas."""
    id_usuario = _extraer_id_usuario(usuario)
    if not id_usuario:
        print("\nNo se pudo identificar el ID del usuario evaluador.")
        input("Presiona Enter para continuar...")
        return

    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        input("Presiona Enter para continuar...")
        return

    try:
        while True:
            cursor.execute(
                """
                SELECT
                    a.id_asignacion,
                    a.id_evaluacion_fk,
                    a.id_evidencia_fk,
                    a.numero_ficha,
                    a.estado_asignacion,
                    a.valoracion_individual,
                    a.observacion,
                    e.nombre_evidencia
                FROM asignaciones_evaluacion a
                INNER JOIN evidencias e ON a.id_evidencia_fk = e.id_evidencia
                WHERE a.id_usuario_fk = %s
                  AND COALESCE(a.estado_asignacion, 'pendiente') != 'calificada'
                  AND a.valoracion_individual IS NULL
                ORDER BY a.id_asignacion DESC
                """,
                (id_usuario,),
            )
            asignaciones = cursor.fetchall()

            print("\n=== EVALUACIONES / EVIDENCIAS PENDIENTES POR CALIFICAR ===")
            if not asignaciones:
                print("No tienes asignaciones pendientes por calificar en este momento.")
                input("Presiona Enter para volver al menú...")
                return

            for idx, asig in enumerate(asignaciones, start=1):
                nom_ev = _leer(asig, "nombre_evidencia", 7)
                estado = _leer(asig, "estado_asignacion", 4) or "pendiente"
                ficha = _leer(asig, "numero_ficha", 3)

                resumen = nom_ev if len(nom_ev) <= 95 else nom_ev[:92] + "..."
                ficha_txt = f" | Ficha: {ficha}" if ficha else ""
                print(f"{idx}) [{estado.upper()}{ficha_txt}] {resumen}")
            print("0) Retroceder")

            op = input("\nElige una asignación para calificar (o '0' para retroceder): ").strip()
            if op == "0" or op.lower() in ("volver", "atras", "atrás"):
                return

            if not op.isdigit() or not (1 <= int(op) <= len(asignaciones)):
                print("\nOpción no válida.")
                continue

            elegida = asignaciones[int(op) - 1]
            id_asig = _leer(elegida, "id_asignacion", 0)
            id_eval = _leer(elegida, "id_evaluacion_fk", 1)
            id_ev = _leer(elegida, "id_evidencia_fk", 2)
            nom_ev_full = _leer(elegida, "nombre_evidencia", 7)

            print(f"\nEvidencia a calificar:\n{nom_ev_full}")

            resultado_cal = _solicitar_calificacion_hibrida()
            if resultado_cal is None:
                continue

            nota_val, grado_cualitativo = resultado_cal

            obs_base = pedir_campo("Observación (escribe '-' si no deseas agregar): ").strip()
            if obs_base == "-":
                obs_final = f"[{grado_cualitativo}]"
            else:
                obs_final = f"[{grado_cualitativo}] {obs_base}"

            porcentaje = round((nota_val / 5.0) * 100, 2)

            cursor.execute(
                """
                UPDATE asignaciones_evaluacion
                SET valoracion_individual = %s,
                    porcentaje_individual = %s,
                    observacion = %s,
                    estado_asignacion = 'calificada',
                    fecha_calificacion = NOW()
                WHERE id_asignacion = %s
                """,
                (nota_val, porcentaje, obs_final, id_asig),
            )

            _recalcular_valoracion_general(cursor, id_eval, id_ev)
            db.commit()
            print(
                f"\n[OK] Calificación registrada: {nota_val} ({porcentaje}%) "
                f"| Grado: {grado_cualitativo}. La asignación se ha retirado de pendientes."
            )

    except Exception as e:
        db.rollback()
        print(f"\nError al gestionar valoraciones: {e}")
        input("Presiona Enter para continuar...")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()