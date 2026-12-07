from usuarios.conexion import conectar
from usuarios.sobras import pedir_campo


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
    """Muestra las evaluaciones/evidencias asignadas al evaluador y permite calificarlas."""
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

            print("\n=== EVALUACIONES / EVIDENCIAS ASIGNADAS ===")
            if not asignaciones:
                print("No tienes asignaciones registradas en este momento.")
                input("Presiona Enter para volver al menú...")
                return

            for idx, asig in enumerate(asignaciones, start=1):
                nom_ev = _leer(asig, "nombre_evidencia", 7)
                estado = _leer(asig, "estado_asignacion", 4) or "pendiente"
                nota = _leer(asig, "valoracion_individual", 5)
                ficha = _leer(asig, "numero_ficha", 3)

                resumen = nom_ev if len(nom_ev) <= 90 else nom_ev[:87] + "..."
                ficha_txt = f" | Ficha: {ficha}" if ficha else ""
                nota_txt = f" | Nota: {nota}" if nota is not None else " | Pendiente"
                print(f"{idx}) [{estado.upper()}{ficha_txt}{nota_txt}] {resumen}")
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

            while True:
                raw_nota = pedir_campo("Valoración (1.0 a 5.0, o '0' para cancelar): ").strip()
                if raw_nota == "0":
                    nota_val = None
                    break
                try:
                    nota_val = round(float(raw_nota.replace(",", ".")), 2)
                    if 1.0 <= nota_val <= 5.0:
                        break
                    print("\nLa nota debe estar entre 1.0 y 5.0.")
                except ValueError:
                    print("\nIngresa un número válido (ejemplo: 4.5).")

            if nota_val is None:
                continue

            obs = pedir_campo("Observación (escribe '-' si no deseas agregar): ").strip()
            if obs == "-":
                obs = None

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
                (nota_val, porcentaje, obs, id_asig),
            )

            _recalcular_valoracion_general(cursor, id_eval, id_ev)
            db.commit()
            print(f"\n[OK] Calificación {nota_val} ({porcentaje}%) registrada correctamente.")

    except Exception as e:
        db.rollback()
        print(f"\nError al gestionar valoraciones: {e}")
        input("Presiona Enter para continuar...")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()