"""Crea la tabla de socios con la vigencia inicial."""

from alembic import op
import sqlalchemy as sa


revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "socios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("telefono", sa.String(16), nullable=False),
        sa.Column("plan_id", sa.Integer(), nullable=False),
        sa.Column("fecha_alta", sa.Date(), nullable=False),
        sa.Column("fecha_vencimiento", sa.Date(), nullable=False),
        sa.Column(
            "primer_pago_pendiente",
            sa.Boolean(create_constraint=True, name="ck_socios_primer_pago"),
            server_default=sa.true(),
            nullable=False,
        ),
        sa.Column(
            "activo",
            sa.Boolean(create_constraint=True, name="ck_socios_activo"),
            server_default=sa.true(),
            nullable=False,
        ),
        sa.CheckConstraint("length(trim(nombre)) BETWEEN 1 AND 100", name="ck_socios_nombre"),
        sa.CheckConstraint("length(telefono) BETWEEN 7 AND 16", name="ck_socios_telefono"),
        sa.CheckConstraint("fecha_vencimiento >= fecha_alta", name="ck_socios_vigencia"),
        sa.ForeignKeyConstraint(["plan_id"], ["planes.id"], name="fk_socios_plan"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("socios")
