import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.infrastructure.database.models import Payment
from app.schemas.payment import PaymentCreate


def create_payment(db: Session, data: PaymentCreate) -> Payment:
    payment = Payment(
        origin_application=data.origin_application,
        amount=data.amount,
        description=data.description,
        expires_at=datetime.now(UTC) + timedelta(minutes=data.expires_in_minutes),
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def get_payment(db: Session, payment_id: uuid.UUID) -> Payment | None:
    return db.get(Payment, payment_id)
