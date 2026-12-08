from alembic import context
from sqlalchemy.engine import Connection

from app.database import motor, preparar_directorio_base_datos
from app.models import Base


def migrar_sin_conexion() -> None:
    context.configure(
        url=motor.url,
        target_metadata=Base.metadata,
        literal_binds=True,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def migrar_con_conexion(conexion: Connection) -> None:
    context.configure(
        connection=conexion,
        target_metadata=Base.metadata,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    migrar_sin_conexion()
else:
    conexion_externa = context.config.attributes.get("connection")
    if conexion_externa is None:
        preparar_directorio_base_datos()
        with motor.connect() as conexion:
            migrar_con_conexion(conexion)
    else:
        migrar_con_conexion(conexion_externa)
