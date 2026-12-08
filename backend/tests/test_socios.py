from datetime import date

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError


RUTA_SOCIOS = "/api/socios"
FECHA_ALTA = date(2026, 12, 1)
DATOS_SOCIO = {"nombre": "Ana Muñoz", "telefono": "+52 (55) 1234-5678"}


@pytest.fixture
def cliente_socios(cliente, monkeypatch):
    from app.main import app
    from app.servicios.socios import fecha_local

    monkeypatch.setitem(app.dependency_overrides, fecha_local, lambda: FECHA_ALTA)
    return cliente


def crear_plan(cliente, duracion_dias=30):
    respuesta = cliente.post(
        "/api/planes",
        json={"nombre": "Mensual", "precio_centavos": 35000, "duracion_dias": duracion_dias},
    )
    assert respuesta.status_code == 201
    return respuesta.json()["id"]


def test_alta_con_plan_activo_crea_vigencia_inicial(cliente_socios, motor_sqlite):
    plan_id = crear_plan(cliente_socios)
    alta = cliente_socios.post(RUTA_SOCIOS, json={**DATOS_SOCIO, "plan_id": plan_id})

    assert alta.status_code == 201
    socio = alta.json()
    assert socio == {
        "id": socio["id"],
        "nombre": DATOS_SOCIO["nombre"],
        "telefono": "+525512345678",
        "plan_id": plan_id,
        "fecha_alta": "2026-12-01",
        "fecha_vencimiento": "2026-12-30",
        "estado_membresia": "vigente",
        "primer_pago_pendiente": True,
        "activo": True,
    }
    assert cliente_socios.get(f"{RUTA_SOCIOS}/{socio['id']}").json() == socio

    with motor_sqlite.connect() as conexion:
        vigencia = conexion.execute(
            text("SELECT plan_id, fecha_alta, fecha_vencimiento FROM socios WHERE id = :id"),
            {"id": socio["id"]},
        ).one()
    assert tuple(vigencia) == (plan_id, "2026-12-01", "2026-12-30")


def test_busca_socios_por_nombre_o_telefono(cliente_socios):
    plan_id = crear_plan(cliente_socios)
    primer_socio = cliente_socios.post(RUTA_SOCIOS, json={**DATOS_SOCIO, "plan_id": plan_id})
    segundo_socio = cliente_socios.post(
        RUTA_SOCIOS, json={"nombre": "Luis Pérez", "telefono": "5511122233", "plan_id": plan_id}
    )
    assert primer_socio.status_code == segundo_socio.status_code == 201

    por_nombre = cliente_socios.get(RUTA_SOCIOS, params={"buscar": "MUÑOZ"})
    por_telefono = cliente_socios.get(RUTA_SOCIOS, params={"buscar": "1234-5678"})
    sin_coincidencias = cliente_socios.get(RUTA_SOCIOS, params={"buscar": "%"})

    assert por_nombre.json() == [primer_socio.json()]
    assert por_telefono.json() == [primer_socio.json()]
    assert sin_coincidencias.json() == []


@pytest.mark.parametrize("estado_plan", ["inexistente", "inactivo", "duracion_invalida"])
def test_rechaza_el_alta_con_un_plan_invalido(cliente_socios, motor_sqlite, estado_plan):
    if estado_plan == "inexistente":
        plan_id = 999
    else:
        duracion = 2**63 - 1 if estado_plan == "duracion_invalida" else 30
        plan_id = crear_plan(cliente_socios, duracion)
        if estado_plan == "inactivo":
            assert cliente_socios.delete(f"/api/planes/{plan_id}").status_code == 204

    respuesta = cliente_socios.post(RUTA_SOCIOS, json={**DATOS_SOCIO, "plan_id": plan_id})

    assert respuesta.status_code == 422
    assert cliente_socios.get(RUTA_SOCIOS).json() == []
    with motor_sqlite.connect() as conexion:
        assert conexion.scalar(text("SELECT count(*) FROM socios")) == 0


def test_edita_contacto_y_desactiva_conservando_la_vigencia(cliente_socios):
    plan_id = crear_plan(cliente_socios)
    alta = cliente_socios.post(RUTA_SOCIOS, json={**DATOS_SOCIO, "plan_id": plan_id})
    assert alta.status_code == 201
    socio = alta.json()
    ruta = f"{RUTA_SOCIOS}/{socio['id']}"

    contacto = {"nombre": "Ana Ruiz", "telefono": "5512345678"}
    edicion = cliente_socios.put(ruta, json=contacto)
    assert edicion.status_code == 200
    assert edicion.json() == {**socio, **contacto}
    assert cliente_socios.delete(ruta).status_code == 204
    assert cliente_socios.get(RUTA_SOCIOS).json() == []
    assert cliente_socios.get(ruta).json() == {**socio, **contacto, "activo": False}


def test_sqlite_rechaza_un_socio_sin_plan_existente(motor_sqlite):
    with pytest.raises(IntegrityError, match="FOREIGN KEY"), motor_sqlite.begin() as conexion:
        conexion.execute(
            text(
                "INSERT INTO socios (nombre, telefono, plan_id, fecha_alta, fecha_vencimiento) "
                "VALUES ('Ana', '5512345678', 999, '2026-12-01', '2026-12-30')"
            )
        )
