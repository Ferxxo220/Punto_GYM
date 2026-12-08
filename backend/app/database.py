from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

from .config import configuracion


motor = create_engine(URL.create("sqlite", database=str(configuracion.database_path)))
crear_sesion = sessionmaker(bind=motor)


def preparar_directorio_base_datos() -> None:
    configuracion.database_path.parent.mkdir(parents=True, exist_ok=True)


def obtener_sesion() -> Iterator[Session]:
    with crear_sesion() as sesion:
        yield sesion
