from sqlalchemy.orm import Session

from ..crud import planes as crud_planes
from ..models import Plan
from ..schemas import PlanEntrada


def crear(sesion: Session, datos: PlanEntrada) -> Plan:
    plan = crud_planes.crear(sesion, **datos.model_dump())
    sesion.commit()
    return plan


def actualizar(sesion: Session, plan: Plan, datos: PlanEntrada) -> Plan:
    crud_planes.actualizar(plan, **datos.model_dump())
    sesion.commit()
    return plan


def desactivar(sesion: Session, plan: Plan) -> None:
    crud_planes.desactivar(plan)
    sesion.commit()
