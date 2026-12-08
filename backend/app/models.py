from datetime import date

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, true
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


class Socio(Base):
    __tablename__ = "socios"
    __table_args__ = (
        CheckConstraint("length(trim(nombre)) BETWEEN 1 AND 100", name="ck_socios_nombre"),
        CheckConstraint("length(telefono) BETWEEN 7 AND 16", name="ck_socios_telefono"),
        CheckConstraint("fecha_vencimiento >= fecha_alta", name="ck_socios_vigencia"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    telefono: Mapped[str] = mapped_column(String(16))
    plan_id: Mapped[int] = mapped_column(ForeignKey("planes.id", name="fk_socios_plan"))
    fecha_alta: Mapped[date]
    fecha_vencimiento: Mapped[date]
    primer_pago_pendiente: Mapped[bool] = mapped_column(
        Boolean(create_constraint=True, name="ck_socios_primer_pago"), server_default=true()
    )
    activo: Mapped[bool] = mapped_column(
        Boolean(create_constraint=True, name="ck_socios_activo"), server_default=true()
    )
