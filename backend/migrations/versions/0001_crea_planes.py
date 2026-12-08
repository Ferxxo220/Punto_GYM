"""Crea la tabla de planes."""

from alembic import op
import sqlalchemy as sa


revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "planes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("precio_centavos", sa.Integer(), nullable=False),
        sa.Column("duracion_dias", sa.Integer(), nullable=False),
        sa.Column(
            "activo",
            sa.Boolean(create_constraint=True, name="ck_planes_activo"),
            server_default=sa.true(),
            nullable=False,
        ),
        sa.CheckConstraint("length(trim(nombre)) BETWEEN 1 AND 100", name="ck_planes_nombre"),
        sa.CheckConstraint("precio_centavos >= 0", name="ck_planes_precio"),
        sa.CheckConstraint("duracion_dias > 0", name="ck_planes_duracion"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("planes")
