from datetime import date, timedelta
from typing import Literal


def calcular_vencimiento(fecha_inicio: date, duracion_dias: int) -> date:
    """Calcula el último día válido contando la fecha de inicio."""
    dias_disponibles = (date.max - fecha_inicio).days + 1
    if not 1 <= duracion_dias <= dias_disponibles:
        raise ValueError("La duración debe ser positiva y permitir una fecha de vencimiento válida.")
    return fecha_inicio + timedelta(days=duracion_dias - 1)


def calcular_vencimiento_pago(
    vencimiento_actual: date,
    fecha_pago: date,
    duracion_dias: int,
    *,
    primer_pago: bool,
) -> date:
    """Aplica el pago al periodo inicial o calcula el vencimiento de una renovación."""
    if primer_pago:
        return vencimiento_actual
    if fecha_pago > vencimiento_actual:
        return calcular_vencimiento(fecha_pago, duracion_dias)
    if vencimiento_actual == date.max:
        raise ValueError("La fecha de inicio de la renovación excede el calendario.")
    inicio_renovacion = vencimiento_actual + timedelta(days=1)
    return calcular_vencimiento(inicio_renovacion, duracion_dias)


def estado_membresia(
    fecha_vencimiento: date, fecha_consulta: date
) -> Literal["vigente", "morosa"]:
    return "vigente" if fecha_consulta <= fecha_vencimiento else "morosa"


def genera_alerta_vencimiento(
    fecha_vencimiento: date, fecha_consulta: date, *, dias_alerta: int
) -> bool:
    if dias_alerta < 0:
        raise ValueError("Los días de alerta deben ser mayores o iguales a cero.")
    dias_restantes = (fecha_vencimiento - fecha_consulta).days
    return 0 <= dias_restantes <= dias_alerta
