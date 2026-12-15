import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.infrastructure.database.connection import get_db
from app.schemas.payment import PaymentCreate, PaymentResponse
from app.services import payment_service

router = APIRouter(prefix="/api/v1/payments", tags=["Payments"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def create_payment(data: PaymentCreate, db: DbSession):
    return payment_service.create_payment(db, data)


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: uuid.UUID, db: DbSession):
    payment = payment_service.get_payment(db, payment_id)
    if payment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Pagamento não encontrado")
    return payment
