from collections.abc import Iterator
from pathlib import Path
from sqlite3 import Connection

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine, URL
from sqlalchemy.orm import Session, sessionmaker

from .config import configuracion


def configurar_conexion_sqlite(conexion: Connection, _registro: object) -> None:
    conexion.execute("PRAGMA foreign_keys = ON").close()
    conexion.create_function("unicode_casefold", 1, str.casefold, deterministic=True)


def crear_motor_sqlite(ruta: Path) -> Engine:
    motor_sqlite = create_engine(URL.create("sqlite", database=str(ruta)))
    event.listen(motor_sqlite, "connect", configurar_conexion_sqlite)
    return motor_sqlite


motor = crear_motor_sqlite(configuracion.database_path)
crear_sesion = sessionmaker(bind=motor)


def preparar_directorio_base_datos() -> None:
    configuracion.database_path.parent.mkdir(parents=True, exist_ok=True)


def obtener_sesion() -> Iterator[Session]:
    with crear_sesion() as sesion:
        yield sesion
