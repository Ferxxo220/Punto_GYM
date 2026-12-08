from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import text
from sqlalchemy.orm import Session

from ..config import configuracion
from ..crud import planes as crud_planes
from ..crud import socios as crud_socios
from ..models import Socio
from ..reglas import calcular_vencimiento, estado_membresia
from ..schemas import SocioDatosContacto, SocioEntrada, SocioSalida


class PlanInvalido(ValueError):
    """El plan elegido no permite registrar la vigencia inicial."""


def fecha_local() -> date:
    return datetime.now(ZoneInfo(configuracion.app_timezone)).date()


def registrar(sesion: Session, datos: SocioEntrada, fecha_alta: date) -> Socio:
    with sesion.begin():
        # Reserva la escritura antes de leer el plan para que no cambie durante el alta.
        sesion.execute(text("BEGIN IMMEDIATE"))
        plan = crud_planes.obtener(sesion, datos.plan_id)
        if plan is None or not plan.activo:
            raise PlanInvalido("Selecciona un plan activo.")

        try:
            vencimiento = calcular_vencimiento(fecha_alta, plan.duracion_dias)
        except ValueError as error:
            raise PlanInvalido("La duración del plan no permite calcular una vigencia válida.") from error

        socio = crud_socios.crear(
            sesion,
            nombre=datos.nombre,
            telefono=datos.telefono,
            plan_id=plan.id,
            fecha_alta=fecha_alta,
            fecha_vencimiento=vencimiento,
        )
    return socio


def describir(socio: Socio, fecha_consulta: date) -> SocioSalida:
    return SocioSalida(
        id=socio.id,
        nombre=socio.nombre,
        telefono=socio.telefono,
        plan_id=socio.plan_id,
        fecha_alta=socio.fecha_alta,
        fecha_vencimiento=socio.fecha_vencimiento,
        estado_membresia=estado_membresia(socio.fecha_vencimiento, fecha_consulta),
        primer_pago_pendiente=socio.primer_pago_pendiente,
        activo=socio.activo,
    )


def actualizar_contacto(sesion: Session, socio: Socio, datos: SocioDatosContacto) -> Socio:
    crud_socios.actualizar_contacto(socio, nombre=datos.nombre, telefono=datos.telefono)
    sesion.commit()
    return socio


def desactivar(sesion: Session, socio: Socio) -> None:
    crud_socios.desactivar(socio)
    sesion.commit()
