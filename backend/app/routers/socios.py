from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from ..crud import socios as crud_socios
from ..database import obtener_sesion
from ..models import Socio
from ..schemas import MAXIMO_ENTERO_SQLITE, SocioDatosContacto, SocioEntrada, SocioSalida
from ..servicios import socios as servicio_socios


router = APIRouter(prefix="/api/socios", tags=["Socios"])
SesionDB = Annotated[Session, Depends(obtener_sesion)]
FechaLocal = Annotated[date, Depends(servicio_socios.fecha_local)]


def cargar_socio(
    socio_id: Annotated[int, Path(gt=0, le=MAXIMO_ENTERO_SQLITE)], sesion: SesionDB
) -> Socio:
    socio = crud_socios.obtener(sesion, socio_id)
    if socio is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Socio no encontrado.")
    return socio


SocioSolicitado = Annotated[Socio, Depends(cargar_socio)]


@router.post("", status_code=status.HTTP_201_CREATED)
def crear_socio(datos: SocioEntrada, sesion: SesionDB, hoy: FechaLocal) -> SocioSalida:
    try:
        socio = servicio_socios.registrar(sesion, datos, hoy)
    except servicio_socios.PlanInvalido as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)
        ) from error
    return servicio_socios.describir(socio, hoy)


@router.get("")
def listar_socios(
    sesion: SesionDB,
    hoy: FechaLocal,
    buscar: Annotated[str | None, Query(max_length=100)] = None,
    incluir_inactivos: bool = False,
) -> list[SocioSalida]:
    socios = crud_socios.listar(sesion, buscar=buscar, incluir_inactivos=incluir_inactivos)
    return [servicio_socios.describir(socio, hoy) for socio in socios]


@router.get("/{socio_id}")
def consultar_socio(socio: SocioSolicitado, hoy: FechaLocal) -> SocioSalida:
    return servicio_socios.describir(socio, hoy)


@router.put("/{socio_id}")
def editar_socio(
    datos: SocioDatosContacto, socio: SocioSolicitado, sesion: SesionDB, hoy: FechaLocal
) -> SocioSalida:
    socio_actualizado = servicio_socios.actualizar_contacto(sesion, socio, datos)
    return servicio_socios.describir(socio_actualizado, hoy)


@router.delete("/{socio_id}", status_code=status.HTTP_204_NO_CONTENT)
def desactivar_socio(socio: SocioSolicitado, sesion: SesionDB) -> None:
    servicio_socios.desactivar(sesion, socio)
