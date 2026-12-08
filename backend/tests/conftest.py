from pathlib import Path

import pytest


@pytest.fixture
def motor_sqlite(tmp_path):
    from alembic import command
    from alembic.config import Config
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL

    ruta_base_datos = tmp_path / "pruebas.sqlite3"
    motor = create_engine(URL.create("sqlite", database=str(ruta_base_datos)))
    alembic = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))

    try:
        with motor.begin() as conexion:
            alembic.attributes["connection"] = conexion
            command.upgrade(alembic, "head")
        yield motor
    finally:
        motor.dispose()


@pytest.fixture
def cliente(motor_sqlite, monkeypatch):
    from fastapi.testclient import TestClient
    from sqlalchemy.orm import Session

    from app import main
    from app.config import configuracion
    from app.database import obtener_sesion

    def obtener_sesion_prueba():
        with Session(motor_sqlite) as sesion:
            yield sesion

    monkeypatch.setattr(configuracion, "database_path", Path(motor_sqlite.url.database))
    monkeypatch.setattr(main, "motor", motor_sqlite)
    monkeypatch.setitem(main.app.dependency_overrides, obtener_sesion, obtener_sesion_prueba)

    with TestClient(main.app) as cliente_prueba:
        yield cliente_prueba
