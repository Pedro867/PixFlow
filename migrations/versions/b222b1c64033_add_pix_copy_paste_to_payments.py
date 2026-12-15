"""add pix copy paste to payments

Revision ID: b222b1c64033
Revises: a98f389e0071
Create Date: 2026-12-15 16:00:34.131750

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b222b1c64033"
down_revision: str | Sequence[str] | None = "a98f389e0071"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("payments", sa.Column("pix_copy_paste", sa.Text(), nullable=True))

    # Cobranças já existentes recebem o código com a configuração atual do recebedor.
    # (Import local: a migration usa o gerador do BR Code como ele é hoje.)
    from app.core.config import settings
    from app.domain.pix import build_pix_copy_paste

    connection = op.get_bind()
    for payment_id, amount in connection.execute(
        sa.text("SELECT id, amount FROM payments")
    ).all():
        code = build_pix_copy_paste(
            pix_key=settings.PIX_KEY,
            merchant_name=settings.PIX_MERCHANT_NAME,
            merchant_city=settings.PIX_MERCHANT_CITY,
            txid=payment_id.hex[:25],
            amount=amount,
        )
        connection.execute(
            sa.text("UPDATE payments SET pix_copy_paste = :code WHERE id = :id"),
            {"code": code, "id": payment_id},
        )

    op.alter_column("payments", "pix_copy_paste", nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("payments", "pix_copy_paste")
