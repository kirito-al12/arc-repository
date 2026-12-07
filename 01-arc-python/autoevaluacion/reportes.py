from usuarios.conexion import conectar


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


def _grado_por_promedio(promedio: float) -> str:
    if promedio < 3.0:
        return "No se cumple"
    if promedio < 3.5:
        return "Insatisfactoriamente"
    if promedio < 4.0:
        return "Aceptablemente"
    if promedio < 4.5:
        return "Alto grado"
    return "Plenamente"


def mostrar_reporte_calificaciones(usuario=None, evidencias_sesion=None):
    """Muestra el reporte de evaluadores asignados, calificaciones individuales y consolidado."""
    db, cursor = _obtener_conexion_y_cursor()
    if not db or not cursor:
        print("\nNo se pudo conectar a la base de datos.")
        input("Presiona Enter para continuar...")
        return

    try:
        while True:
            print("\n=== EVALUADORES / RESULTADOS DE CALIFICACIÓN ===")
            print("1) Ver detalle de asignaciones y calificaciones por evaluador")
            print("2) Ver consolidado general por evidencia")
            print("0) Retroceder")

            op = input("\nElige una opción (o '0' para retroceder): ").strip()
            if op == "0" or op.lower() in ("volver", "atras", "atrás"):
                return

            if op == "1":
                try:
                    cursor.execute(
                        """
                        SELECT
                            a.id_asignacion,
                            u.nombre AS nombre_evaluador,
                            e.nombre_evidencia,
                            a.numero_ficha,
                            a.estado_asignacion,
                            a.valoracion_individual,
                            a.porcentaje_individual,
                            a.observacion,
                            a.fecha_calificacion
                        FROM asignaciones_evaluacion a
                        LEFT JOIN usuarios u ON a.id_usuario_fk = u.id
                        LEFT JOIN evidencias e ON a.id_evidencia_fk = e.id_evidencia
                        ORDER BY a.id_asignacion DESC
                        """
                    )
                except Exception:
                    cursor.execute(
                        """
                        SELECT
                            a.id_asignacion,
                            u.nombre AS nombre_evaluador,
                            e.nombre_evidencia,
                            NULL AS numero_ficha,
                            a.estado_asignacion,
                            a.valoracion_individual,
                            a.porcentaje_individual,
                            a.observacion,
                            a.fecha_calificacion
                        FROM asignaciones_evaluacion a
                        LEFT JOIN usuarios u ON a.id_usuario_fk = u.id
                        LEFT JOIN evidencias e ON a.id_evidencia_fk = e.id_evidencia
                        ORDER BY a.id_asignacion DESC
                        """
                    )

                filas = cursor.fetchall()
                print("\n--- DETALLE POR EVALUADOR ---")
                if not filas:
                    print("No hay asignaciones registradas todavía.")
                else:
                    for idx, f in enumerate(filas, start=1):
                        ev_nom = _leer(f, "nombre_evaluador", 1) or "Sin usuario"
                        nom_ev = _leer(f, "nombre_evidencia", 2) or "Evidencia"
                        ficha = _leer(f, "numero_ficha", 3)
                        estado = _leer(f, "estado_asignacion", 4) or "pendiente"
                        nota = _leer(f, "valoracion_individual", 5)
                        pct = _leer(f, "porcentaje_individual", 6)
                        obs = _leer(f, "observacion", 7)

                        resumen_ev = nom_ev if len(nom_ev) <= 75 else nom_ev[:72] + "..."
                        ficha_txt = f" | Ficha: {ficha}" if ficha else ""
                        if nota is not None:
                            nota_txt = f"Nota: {nota} ({pct if pct is not None else round((float(nota)/5.0)*100, 2)}%)"
                        else:
                            nota_txt = "Sin calificar"

                        print(f"{idx}) [{estado.upper()}] Evaluador: {ev_nom}{ficha_txt} | {nota_txt}")
                        print(f"   Evidencia: {resumen_ev}")
                        if obs:
                            print(f"   Observación: {obs}")

                input("\nPresiona Enter para continuar...")

            elif op == "2":
                cursor.execute(
                    """
                    SELECT
                        e.id_evidencia,
                        e.nombre_evidencia,
                        vg.promedio_general,
                        vg.porcentaje_general,
                        vg.total_evaluadores,
                        COUNT(a.id_asignacion) AS total_asignados,
                        AVG(a.valoracion_individual) AS prom_calculado,
                        COUNT(a.valoracion_individual) AS eval_calificados
                    FROM evidencias e
                    INNER JOIN asignaciones_evaluacion a ON a.id_evidencia_fk = e.id_evidencia
                    LEFT JOIN valoraciones_generales vg
                        ON vg.id_evidencia_fk = a.id_evidencia_fk
                       AND vg.id_evaluacion_fk = a.id_evaluacion_fk
                    GROUP BY
                        e.id_evidencia,
                        e.nombre_evidencia,
                        vg.promedio_general,
                        vg.porcentaje_general,
                        vg.total_evaluadores
                    ORDER BY e.id_evidencia
                    """
                )
                filas = cursor.fetchall()
                print("\n--- CONSOLIDADO GENERAL POR EVIDENCIA ---")
                if not filas:
                    print("No hay evidencias con asignaciones o valoraciones registradas.")
                else:
                    for idx, f in enumerate(filas, start=1):
                        nom_ev = _leer(f, "nombre_evidencia", 1) or "Evidencia"
                        prom_vg = _leer(f, "promedio_general", 2)
                        pct_vg = _leer(f, "porcentaje_general", 3)
                        tot_vg = _leer(f, "total_evaluadores", 4)
                        tot_asig = _leer(f, "total_asignados", 5) or 0
                        prom_calc = _leer(f, "prom_calculado", 6)
                        calif_cnt = _leer(f, "eval_calificados", 7) or 0

                        resumen_ev = nom_ev if len(nom_ev) <= 80 else nom_ev[:77] + "..."
                        if prom_vg is not None:
                            prom_final = round(float(prom_vg), 2)
                            pct_final = round(float(pct_vg), 2) if pct_vg is not None else round((prom_final / 5.0) * 100, 2)
                            cant_final = tot_vg if tot_vg is not None else calif_cnt
                        elif prom_calc is not None:
                            prom_final = round(float(prom_calc), 2)
                            pct_final = round((prom_final / 5.0) * 100, 2)
                            cant_final = calif_cnt
                        else:
                            prom_final = None
                            pct_final = None
                            cant_final = 0

                        print(f"{idx}) {resumen_ev}")
                        if prom_final is not None:
                            grado = _grado_por_promedio(prom_final)
                            print(
                                f"   Promedio: {prom_final} / 5.0 ({pct_final}%) | "
                                f"Grado: {grado} | Calificados: {cant_final}/{tot_asig}"
                            )
                        else:
                            print(f"   Aún sin calificaciones ({calif_cnt}/{tot_asig} evaluadores han calificado)")

                input("\nPresiona Enter para continuar...")

            else:
                print("\nOpción no válida.")

    except Exception as e:
        print(f"\nError al mostrar el reporte: {e}")
        input("Presiona Enter para continuar...")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()