from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .database import motor, obtener_sesion, preparar_directorio_base_datos
from .routers import planes, socios


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
    preparar_directorio_base_datos()
    try:
        yield
    finally:
        motor.dispose()


app = FastAPI(title="Punto de venta", lifespan=ciclo_de_vida)
app.include_router(planes.router)
app.include_router(socios.router)

DIRECTORIO_FRONTEND = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/frontend", StaticFiles(directory=DIRECTORIO_FRONTEND), name="frontend")


@app.get("/", include_in_schema=False)
def menu_principal() -> FileResponse:
    return FileResponse(DIRECTORIO_FRONTEND / "index.html")


@app.get("/api/salud", responses={503: {"description": "SQLite no disponible"}})
def comprobar_salud(sesion: Annotated[Session, Depends(obtener_sesion)]) -> dict[str, str]:
    try:
        sesion.execute(text("SELECT 1")).scalar_one()
    except SQLAlchemyError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No se pudo conectar con SQLite.",
        ) from error
    return {"estado": "ok"}
