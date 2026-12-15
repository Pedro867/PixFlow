import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.core.config import settings
from app.domain.enums.payment_status import PaymentStatus
from app.domain.pix import build_pix_copy_paste
from app.infrastructure.database.models import Payment
from app.repositories.payment_repository import PaymentRepository
from app.schemas.payment import PaymentCreate


def create_payment(db: Session, data: PaymentCreate) -> Payment:
    payment_id = uuid.uuid4()
    payment = Payment(
        id=payment_id,
        origin_application=data.origin_application,
        amount=data.amount,
        description=data.description,
        pix_copy_paste=build_pix_copy_paste(
            pix_key=settings.PIX_KEY,
            merchant_name=settings.PIX_MERCHANT_NAME,
            merchant_city=settings.PIX_MERCHANT_CITY,
            # Identificador da cobrança no Pix (máx. 25 caracteres alfanuméricos).
            txid=payment_id.hex[:25],
            amount=data.amount,
        ),
        expires_at=datetime.now(UTC) + timedelta(minutes=data.expires_in_minutes),
    )
    return PaymentRepository(db).add(payment)


def get_payment(db: Session, payment_id: uuid.UUID) -> Payment | None:
    repository = PaymentRepository(db)
    payment = repository.get_by_id(payment_id)

    # Expiração sob demanda: só cobranças pendentes vencidas viram EXPIRED.
    if (
        payment is not None
        and payment.status == PaymentStatus.PENDING
        and payment.expires_at <= datetime.now(UTC)
    ):
        payment.status = PaymentStatus.EXPIRED
        repository.save(payment)

    return payment
