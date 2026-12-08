from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..models import Socio
from ..schemas import compactar_telefono


def crear(
    sesion: Session,
    *,
    nombre: str,
    telefono: str,
    plan_id: int,
    fecha_alta: date,
    fecha_vencimiento: date,
) -> Socio:
    socio = Socio(
        nombre=nombre,
        telefono=telefono,
        plan_id=plan_id,
        fecha_alta=fecha_alta,
        fecha_vencimiento=fecha_vencimiento,
    )
    sesion.add(socio)
    return socio


def listar(sesion: Session, *, buscar: str | None, incluir_inactivos: bool) -> list[Socio]:
    consulta = select(Socio).order_by(Socio.id)
    if not incluir_inactivos:
        consulta = consulta.where(Socio.activo.is_(True))

    termino = (buscar or "").strip()
    if termino:
        filtros = [func.unicode_casefold(Socio.nombre).contains(termino.casefold(), autoescape=True)]
        telefono = compactar_telefono(termino)
        if telefono:
            filtros.append(Socio.telefono.contains(telefono, autoescape=True))
        consulta = consulta.where(or_(*filtros))

    return list(sesion.scalars(consulta))


def obtener(sesion: Session, socio_id: int) -> Socio | None:
    return sesion.get(Socio, socio_id)


def actualizar_contacto(socio: Socio, *, nombre: str, telefono: str) -> None:
    socio.nombre = nombre
    socio.telefono = telefono


def desactivar(socio: Socio) -> None:
    socio.activo = False
