import re
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator


MAXIMO_ENTERO_SQLITE = 2**63 - 1


class PlanEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
        Field(examples=["Mensual"]),
    ]
    precio_centavos: Annotated[
        int, Field(strict=True, ge=0, le=MAXIMO_ENTERO_SQLITE, examples=[35000])
    ]
    duracion_dias: Annotated[
        int, Field(strict=True, gt=0, le=MAXIMO_ENTERO_SQLITE, examples=[30])
    ]


class PlanSalida(PlanEntrada):
    model_config = ConfigDict(from_attributes=True)

    id: Annotated[int, Field(examples=[1])]
    activo: bool


SEPARADORES_TELEFONO = str.maketrans("", "", " ().-")


def compactar_telefono(telefono: str) -> str:
    return telefono.translate(SEPARADORES_TELEFONO)


class SocioDatosContacto(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
        Field(examples=["Ana Muñoz"]),
    ]
    telefono: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=40),
        Field(examples=["+52 55 1234 5678"]),
    ]

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, telefono: str) -> str:
        compacto = compactar_telefono(telefono)
        if re.fullmatch(r"\+?[0-9]{7,15}", compacto) is None:
            raise ValueError("El teléfono debe contener de 7 a 15 dígitos y puede empezar con +.")
        return compacto


class SocioEntrada(SocioDatosContacto):
    plan_id: Annotated[int, Field(strict=True, gt=0, le=MAXIMO_ENTERO_SQLITE, examples=[1])]


class SocioSalida(SocioEntrada):
    id: Annotated[int, Field(examples=[1])]
    fecha_alta: date
    fecha_vencimiento: date
    estado_membresia: Literal["vigente", "morosa"]
    primer_pago_pendiente: bool
    activo: bool
