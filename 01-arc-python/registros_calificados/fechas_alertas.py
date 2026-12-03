from datetime import date, timedelta


def sumar_anos(fecha: date, anos: float) -> date:
    """Suma o resta años exactos (si cae en 29 de feb y no es bisiesto, usa el 28)."""
    try:
        return fecha.replace(year=fecha.year + int(anos))
    except ValueError:
        return fecha.replace(year=fecha.year + int(anos), day=28)


def calcular_fechas_registro(fecha_inicio: date, fecha_actual: date | None = None) -> dict:
    """Calcula vigencia (7 años), evaluaciones (cada 2 años) y aviso de renovación."""
    if fecha_actual is None:
        fecha_actual = date.today()

    fecha_fin = sumar_anos(fecha_inicio, 7)

    # Evaluaciones cada 2 años dentro de la vigencia de 7 años
    fechas_evaluacion = [
        sumar_anos(fecha_inicio, 2),
        sumar_anos(fecha_inicio, 5),
        sumar_anos(fecha_inicio, 7),
    ]

    proxima_evaluacion = None
    for fecha_eval in fechas_evaluacion:
        if fecha_eval >= fecha_actual:
            proxima_evaluacion = fecha_eval
            break

    # Aviso de renovación: 1 año y 1 día antes de que termine el registro
    un_ano_antes_fin = sumar_anos(fecha_fin, -1)
    fecha_aviso_renovacion = un_ano_antes_fin - timedelta(days=1)
    debe_avisar_renovacion = fecha_actual >= fecha_aviso_renovacion

    return {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "fechas_evaluacion": fechas_evaluacion,
        "proxima_evaluacion": proxima_evaluacion,
        "fecha_aviso_renovacion": fecha_aviso_renovacion,
        "debe_avisar_renovacion": debe_avisar_renovacion,
    }