from usuarios.acciones import pedir_campo

CARGOS_PERMITIDOS = {
    1: "Instructor",
    2: "Aprendiz",
    3: "Egresado",
    4: "Coordinador",
}

CARGOS_MULTIPLES = {"Instructor", "Aprendiz", "Egresado"}


def _solicitar_cargos_asignados() -> list[dict]:
    """
    Solicita al menos 4 cargos para valorar la evidencia.
    - Instructor, Aprendiz, Egresado: pueden repetirse (varios).
    - Coordinador: máximo 1 por área específica.
    """
    asignaciones = []
    coordinadores_por_area = set()

    print("\n--- Asignación de cargos (mínimo 4 en total) ---")
    print("Nota: Instructor, Aprendiz y Egresado pueden ser varios.")
    print("      Coordinador solo puede asignarse 1 por área específica.")

    while True:
        print("\nCargos disponibles:")
        for k, nombre in CARGOS_PERMITIDOS.items():
            print(f"{k}) {nombre}")

        if len(asignaciones) >= 4:
            print("0) Terminar asignación de cargos")

        seleccion = input("Elige un cargo (número): ").strip()

        if seleccion == "0" and len(asignaciones) >= 4:
            break

        if not seleccion.isdigit() or int(seleccion) not in CARGOS_PERMITIDOS:
            print("\nOpción de cargo no válida.")
            continue

        cargo_nombre = CARGOS_PERMITIDOS[int(seleccion)]
        area = None

        if cargo_nombre == "Coordinador":
            area = pedir_campo("Área específica del coordinador (ej. Académica, Misional, Bienestar): ").strip().lower()
            if area in coordinadores_por_area:
                print(f"\nYa hay un Coordinador asignado para el área '{area}'. Solo se permite 1 por área.")
                continue
            coordinadores_por_area.add(area)

        nombre_evaluador = pedir_campo(f"Nombre o identificador del {cargo_nombre}: ")

        asignaciones.append({
            "cargo": cargo_nombre,
            "area": area,
            "evaluador": nombre_evaluador,
            "calificacion": None,
        })

        print(f"Asignado: {cargo_nombre}" + (f" (Área: {area})" if area else "") + f" -> {nombre_evaluador}")
        print(f"Total de cargos asignados hasta ahora: {len(asignaciones)} (mínimo requerido: 4)")

    return asignaciones


def registrar_evidencia_documental(evidencias_guardadas: list | None = None) -> dict:
    """Simula la carga de una evidencia documental con su pregunta y cargos asignados."""
    if evidencias_guardadas is None:
        evidencias_guardadas = []

    print("\n=== CARGA SIMULADA DE EVIDENCIA DOCUMENTAL ===")
    codigo_evidencia = pedir_campo("Código o nombre de la evidencia: ")
    pregunta = pedir_campo("Pregunta o criterio a evaluar con esta evidencia: ")
    archivo_simulado = pedir_campo("Nombre o ruta simulada del documento (ej. plan_estudios.pdf): ")

    cargos = _solicitar_cargos_asignados()

    evidencia = {
        "codigo": codigo_evidencia,
        "pregunta": pregunta,
        "archivo": archivo_simulado,
        "cargos_asignados": cargos,
    }
    evidencias_guardadas.append(evidencia)

    print(f"\nEvidencia '{codigo_evidencia}' registrada con {len(cargos)} cargos asignados.")
    return evidencia