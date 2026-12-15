import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums.payment_status import PaymentStatus


class PaymentCreate(BaseModel):
    """Payload de criação de cobrança."""

    model_config = ConfigDict(str_strip_whitespace=True)

    origin_application: str = Field(
        min_length=1, max_length=100, examples=["e-commerce"]
    )
    # Omitido: cobrança sem valor predefinido.
    amount: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2, examples=["149.90"]
    )
    description: str | None = Field(
        default=None, max_length=255, examples=["Pedido #1024"]
    )
    # O servidor calcula o `expires_at` a partir da criação.
    expires_in_minutes: int = Field(default=30, ge=1, le=1440)


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    origin_application: str
    amount: Decimal | None
    description: str | None
    status: PaymentStatus
    expires_at: datetime
    created_at: datetime
    updated_at: datetime
