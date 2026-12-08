from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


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
