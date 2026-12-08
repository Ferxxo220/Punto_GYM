from datetime import date

import pytest

from app.reglas import (
    calcular_vencimiento,
    calcular_vencimiento_pago,
    estado_membresia,
    genera_alerta_vencimiento,
)


FECHA_ALTA = date(2026, 12, 1)
VENCIMIENTO = date(2026, 12, 30)
FECHA_CONSULTA_ALERTA = date(2026, 12, 8)


@pytest.mark.parametrize(
    ("fecha_inicio", "duracion_dias", "vencimiento_esperado"),
    [
        pytest.param(FECHA_ALTA, 1, FECHA_ALTA, id="un_dia"),
        pytest.param(FECHA_ALTA, 30, VENCIMIENTO, id="treinta_dias"),
        pytest.param(date(2026, 12, 31), 2, date(2027, 1, 1), id="cambio_de_anio"),
        pytest.param(date(2028, 2, 28), 2, date(2028, 2, 29), id="anio_bisiesto"),
        pytest.param(date.max, 1, date.max, id="ultima_fecha_del_calendario"),
    ],
)
def test_vencimiento_incluye_el_dia_de_inicio(fecha_inicio, duracion_dias, vencimiento_esperado):
    assert calcular_vencimiento(fecha_inicio, duracion_dias) == vencimiento_esperado


@pytest.mark.parametrize("duracion_invalida", [0, -1, 2**63 - 1])
def test_vencimiento_rechaza_duraciones_invalidas(duracion_invalida):
    with pytest.raises(ValueError, match="duración"):
        calcular_vencimiento(FECHA_ALTA, duracion_invalida)


@pytest.mark.parametrize(
    ("fecha_consulta", "estado_esperado"),
    [
        pytest.param(date(2026, 12, 29), "vigente", id="antes_del_vencimiento"),
        pytest.param(VENCIMIENTO, "vigente", id="dia_del_vencimiento"),
        pytest.param(date(2026, 12, 31), "morosa", id="dia_siguiente"),
    ],
)
def test_estado_membresia_en_el_limite(fecha_consulta, estado_esperado):
    assert estado_membresia(VENCIMIENTO, fecha_consulta) == estado_esperado


@pytest.mark.parametrize(
    "fecha_pago",
    [
        pytest.param(date(2026, 12, 10), id="pago_anticipado"),
        pytest.param(VENCIMIENTO, id="pago_al_vencimiento"),
        pytest.param(date(2027, 1, 2), id="pago_atrasado"),
    ],
)
def test_primer_pago_conserva_el_vencimiento_del_alta(fecha_pago):
    assert calcular_vencimiento_pago(VENCIMIENTO, fecha_pago, 30, primer_pago=True) == VENCIMIENTO


@pytest.mark.parametrize(
    ("fecha_pago", "vencimiento_esperado"),
    [
        pytest.param(date(2026, 12, 10), date(2027, 1, 29), id="renovacion_anticipada"),
        pytest.param(VENCIMIENTO, date(2027, 1, 29), id="renovacion_al_vencimiento"),
        pytest.param(date(2026, 12, 31), date(2027, 1, 29), id="renovacion_al_dia_siguiente"),
        pytest.param(date(2027, 1, 2), date(2027, 1, 31), id="renovacion_despues_de_vencer"),
    ],
)
def test_renovacion_desde_vencimiento_o_fecha_de_pago(fecha_pago, vencimiento_esperado):
    assert (
        calcular_vencimiento_pago(VENCIMIENTO, fecha_pago, 30, primer_pago=False)
        == vencimiento_esperado
    )


def test_renovacion_rechaza_inicio_fuera_del_calendario():
    with pytest.raises(ValueError, match="calendario"):
        calcular_vencimiento_pago(date.max, date.max, 1, primer_pago=False)


@pytest.mark.parametrize(
    ("fecha_vencimiento", "alerta_esperada"),
    [
        pytest.param(date(2026, 12, 7), False, id="vencio_ayer"),
        pytest.param(FECHA_CONSULTA_ALERTA, True, id="vence_hoy"),
        pytest.param(date(2026, 12, 9), True, id="vence_manana"),
        pytest.param(date(2026, 12, 15), True, id="vence_en_siete_dias"),
        pytest.param(date(2026, 12, 16), False, id="vence_en_ocho_dias"),
    ],
)
def test_alerta_incluye_hoy_y_los_siguientes_siete_dias(fecha_vencimiento, alerta_esperada):
    assert (
        genera_alerta_vencimiento(fecha_vencimiento, FECHA_CONSULTA_ALERTA, dias_alerta=7)
        is alerta_esperada
    )


def test_alerta_de_cero_dias_incluye_solo_hoy():
    assert genera_alerta_vencimiento(FECHA_CONSULTA_ALERTA, FECHA_CONSULTA_ALERTA, dias_alerta=0)
    assert not genera_alerta_vencimiento(
        date(2026, 12, 9), FECHA_CONSULTA_ALERTA, dias_alerta=0
    )


def test_alerta_rechaza_un_plazo_negativo():
    with pytest.raises(ValueError, match="días de alerta"):
        genera_alerta_vencimiento(VENCIMIENTO, FECHA_CONSULTA_ALERTA, dias_alerta=-1)
