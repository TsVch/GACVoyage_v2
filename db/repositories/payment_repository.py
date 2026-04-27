from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Payment
from db.schemas import PaymentCreate


class PaymentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: PaymentCreate) -> Payment:
        payment = Payment(**payload.model_dump())
        self.session.add(payment)
        await self.session.flush()
        return payment
