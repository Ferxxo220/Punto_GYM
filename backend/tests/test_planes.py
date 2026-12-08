import pytest
from sqlalchemy import text


RUTA_PLANES = "/api/planes"
DATOS_PLAN = {"nombre": "Mensual", "precio_centavos": 35000, "duracion_dias": 30}


def test_alta_consulta_edicion_y_baja_persisten_en_sqlite(cliente, motor_sqlite):
    assert cliente.get(RUTA_PLANES).json() == []

    alta = cliente.post(RUTA_PLANES, json={**DATOS_PLAN, "nombre": " Mensual "})
    assert alta.status_code == 201
    plan_id = alta.json()["id"]
    ruta_plan = f"{RUTA_PLANES}/{plan_id}"
    creado = {**DATOS_PLAN, "id": plan_id, "activo": True}

    assert alta.json() == creado
    assert cliente.get(RUTA_PLANES).json() == [creado]
    assert cliente.get(ruta_plan).json() == creado

    datos_editados = {"nombre": "Bimestral", "precio_centavos": 65000, "duracion_dias": 60}
    edicion = cliente.put(ruta_plan, json=datos_editados)
    assert edicion.status_code == 200
    editado = {**datos_editados, "id": plan_id, "activo": True}
    assert edicion.json() == editado
    assert cliente.get(ruta_plan).json() == editado

    baja = cliente.delete(ruta_plan)
    assert baja.status_code == 204
    assert baja.content == b""
    assert cliente.delete(ruta_plan).status_code == 204
    assert cliente.get(RUTA_PLANES).json() == []
    dado_de_baja = {**editado, "activo": False}
    assert cliente.get(ruta_plan).json() == dado_de_baja
    assert cliente.get(RUTA_PLANES, params={"incluir_inactivos": True}).json() == [dado_de_baja]

    with motor_sqlite.connect() as conexion:
        fila = conexion.execute(
            text("SELECT id, nombre, precio_centavos, duracion_dias, activo FROM planes WHERE id = :id"),
            {"id": plan_id},
        ).mappings().one()
    assert dict(fila) == dado_de_baja


@pytest.mark.parametrize(
    "datos_invalidos",
    [
        {"nombre": "   "},
        {"nombre": "x" * 101},
        {"precio_centavos": -1},
        {"precio_centavos": 12.5},
        {"precio_centavos": 2**63},
        {"duracion_dias": 0},
        {"duracion_dias": True},
        {"activo": False},
    ],
)
def test_rechaza_altas_invalidas(cliente, datos_invalidos):
    respuesta = cliente.post(RUTA_PLANES, json={**DATOS_PLAN, **datos_invalidos})

    assert respuesta.status_code == 422
    assert cliente.get(RUTA_PLANES).json() == []


def test_edicion_invalida_conserva_el_plan(cliente):
    creado = cliente.post(RUTA_PLANES, json=DATOS_PLAN).json()
    ruta_plan = f"{RUTA_PLANES}/{creado['id']}"

    respuesta = cliente.put(ruta_plan, json={**DATOS_PLAN, "duracion_dias": -2})

    assert respuesta.status_code == 422
    assert cliente.get(ruta_plan).json() == creado


def test_operaciones_sobre_planes_inexistentes_devuelven_404(cliente):
    ruta = f"{RUTA_PLANES}/1"

    assert cliente.get(ruta).status_code == 404
    assert cliente.put(ruta, json=DATOS_PLAN).status_code == 404
    assert cliente.delete(ruta).status_code == 404
