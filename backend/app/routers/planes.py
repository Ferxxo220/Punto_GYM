from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from ..crud import planes as crud_planes
from ..database import obtener_sesion
from ..models import Plan
from ..schemas import MAXIMO_ENTERO_SQLITE, PlanEntrada, PlanSalida
from ..servicios import planes as servicio_planes


router = APIRouter(prefix="/api/planes", tags=["Planes"])
SesionDB = Annotated[Session, Depends(obtener_sesion)]


def cargar_plan(plan_id: Annotated[int, Path(gt=0, le=MAXIMO_ENTERO_SQLITE)], sesion: SesionDB) -> Plan:
    plan = crud_planes.obtener(sesion, plan_id)
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan no encontrado.")
    return plan


PlanSolicitado = Annotated[Plan, Depends(cargar_plan)]


@router.post("", response_model=PlanSalida, status_code=status.HTTP_201_CREATED)
def crear_plan(datos: PlanEntrada, sesion: SesionDB) -> Plan:
    return servicio_planes.crear(sesion, datos)


@router.get("", response_model=list[PlanSalida])
def listar_planes(sesion: SesionDB, incluir_inactivos: bool = False) -> list[Plan]:
    return crud_planes.listar(sesion, incluir_inactivos=incluir_inactivos)


@router.get("/{plan_id}", response_model=PlanSalida)
def consultar_plan(plan: PlanSolicitado) -> Plan:
    return plan


@router.put("/{plan_id}", response_model=PlanSalida)
def editar_plan(datos: PlanEntrada, plan: PlanSolicitado, sesion: SesionDB) -> Plan:
    return servicio_planes.actualizar(sesion, plan, datos)


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def desactivar_plan(plan: PlanSolicitado, sesion: SesionDB) -> None:
    servicio_planes.desactivar(sesion, plan)
