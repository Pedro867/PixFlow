import uuid

from sqlalchemy.orm import Session

from app.infrastructure.database.models import Payment


class PaymentRepository:
    """Acesso ao banco de dados para `Payment`, sem regras de negócio."""

    def __init__(self, db: Session):
        self.db = db

    def add(self, payment: Payment) -> Payment:
        self.db.add(payment)
        return self.save(payment)

    def save(self, payment: Payment) -> Payment:
        self.db.commit()
        self.db.refresh(payment)
        return payment

    def get_by_id(self, payment_id: uuid.UUID) -> Payment | None:
        return self.db.get(Payment, payment_id)
