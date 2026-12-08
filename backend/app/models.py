from sqlalchemy import Boolean, CheckConstraint, Integer, String, true
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Plan(Base):
    __tablename__ = "planes"
    __table_args__ = (
        CheckConstraint("length(trim(nombre)) BETWEEN 1 AND 100", name="ck_planes_nombre"),
        CheckConstraint("precio_centavos >= 0", name="ck_planes_precio"),
        CheckConstraint("duracion_dias > 0", name="ck_planes_duracion"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    precio_centavos: Mapped[int]
    duracion_dias: Mapped[int]
    activo: Mapped[bool] = mapped_column(
        Boolean(create_constraint=True, name="ck_planes_activo"), server_default=true()
    )
