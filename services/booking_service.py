from datetime import date
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Booking, PaymentMethod, PaymentStatus
from db.schemas import BookingCreate, PaymentCreate
from db.repositories.blocked_date_repository import BlockedDateRepository
from db.repositories.booking_repository import BookingRepository
from db.repositories.excursion_repository import ExcursionRepository
from db.repositories.payment_repository import PaymentRepository
from db.repositories.user_repository import UserRepository


class BookingError(Exception):
    pass


class BookingService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.user_repo = UserRepository(session)
        self.excursion_repo = ExcursionRepository(session)
        self.booking_repo = BookingRepository(session)
        self.blocked_repo = BlockedDateRepository(session)
        self.payment_repo = PaymentRepository(session)

    async def create_booking(
        self,
        telegram_id: int,
        full_name: str,
        phone: str,
        excursion_id: int,
        excursion_date: date,
        persons: int,
        consent_accepted: bool,
        signature_text: str | None,
        payment_method: PaymentMethod = PaymentMethod.cash,
    ) -> Booking:
        if persons < 1:
            raise BookingError("Persons should be at least 1")
        if not consent_accepted:
            raise BookingError("Consent is required")

        excursion = await self.excursion_repo.get(excursion_id)
        if excursion is None or not excursion.is_active:
            raise BookingError("Excursion unavailable")

        blocked = await self.blocked_repo.get_date(excursion_id, excursion_date)
        if blocked is not None:
            raise BookingError(f"Date blocked by admin: {blocked.reason}")

        booked = await self.booking_repo.booked_seats_for_date(excursion_id, excursion_date)
        if booked + persons > excursion.max_people:
            raise BookingError("Not enough seats available")

        user = await self.user_repo.create_or_update(telegram_id, full_name, phone)
        booking = await self.booking_repo.create(
            BookingCreate(
                user_id=user.id,
                excursion_id=excursion_id,
                excursion_date=excursion_date,
                persons=persons,
                consent_accepted=consent_accepted,
                signature_text=signature_text,
            )
        )
        await self.payment_repo.create(
            PaymentCreate(
                booking_id=booking.id,
                amount=Decimal(excursion.price) * persons,
                method=payment_method,
                status=PaymentStatus.unpaid if payment_method != PaymentMethod.cash else PaymentStatus.paid,
                provider_ref="MOCK-PENDING" if payment_method != PaymentMethod.cash else "CASH",
            )
        )
        await self.session.commit()
        return booking
