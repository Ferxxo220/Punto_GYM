from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Plan


def crear(sesion: Session, *, nombre: str, precio_centavos: int, duracion_dias: int) -> Plan:
    plan = Plan(nombre=nombre, precio_centavos=precio_centavos, duracion_dias=duracion_dias)
    sesion.add(plan)
    return plan


def listar(sesion: Session, *, incluir_inactivos: bool) -> list[Plan]:
    consulta = select(Plan).order_by(Plan.id)
    if not incluir_inactivos:
        consulta = consulta.where(Plan.activo.is_(True))
    return list(sesion.scalars(consulta))


def obtener(sesion: Session, plan_id: int) -> Plan | None:
    return sesion.get(Plan, plan_id)


def actualizar(plan: Plan, *, nombre: str, precio_centavos: int, duracion_dias: int) -> None:
    plan.nombre = nombre
    plan.precio_centavos = precio_centavos
    plan.duracion_dias = duracion_dias


def desactivar(plan: Plan) -> None:
    plan.activo = False
