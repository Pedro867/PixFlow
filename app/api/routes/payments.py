import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.rate_limit import global_key, limiter
from app.infrastructure.database.connection import get_db
from app.schemas.payment import PaymentCreate, PaymentResponse
from app.services import payment_service

router = APIRouter(prefix="/api/v1/payments", tags=["Payments"])

DbSession = Annotated[Session, Depends(get_db)]


# Os decoradores de limite são avaliados de baixo para cima: primeiro o limite por IP,
# depois o global (assim uma requisição barrada por IP não gasta o teto global).
@router.post("", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(
    lambda: settings.RATE_LIMIT_CREATE_GLOBAL,
    key_func=global_key,
)
@limiter.limit(lambda: settings.RATE_LIMIT_CREATE)
def create_payment(request: Request, data: PaymentCreate, db: DbSession):
    return payment_service.create_payment(db, data)


@router.get("/{payment_id}", response_model=PaymentResponse)
@limiter.limit(lambda: settings.RATE_LIMIT_READ)
def get_payment(request: Request, payment_id: uuid.UUID, db: DbSession):
    payment = payment_service.get_payment(db, payment_id)
    if payment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Pagamento não encontrado")
    return payment
