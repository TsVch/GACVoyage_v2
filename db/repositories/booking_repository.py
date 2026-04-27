from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from db.models import Booking, BookingStatus
from db.schemas import BookingCreate


class BookingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: BookingCreate) -> Booking:
        booking = Booking(**payload.model_dump())
        self.session.add(booking)
        await self.session.flush()
        return booking

    async def get(self, booking_id: int) -> Booking | None:
        stmt = (
            select(Booking)
            .options(joinedload(Booking.excursion), joinedload(Booking.user))
            .where(Booking.id == booking_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_all(self) -> list[Booking]:
        stmt = (
            select(Booking)
            .options(joinedload(Booking.user), joinedload(Booking.excursion))
            .order_by(Booking.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def booked_seats_for_date(self, excursion_id: int, target_date: date) -> int:
        stmt = select(func.coalesce(func.sum(Booking.persons), 0)).where(
            Booking.excursion_id == excursion_id,
            Booking.excursion_date == target_date,
            Booking.status != BookingStatus.canceled,
        )
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def date_loads(self, excursion_id: int, start_date: date, end_date: date) -> dict[date, int]:
        stmt = (
            select(Booking.excursion_date, func.coalesce(func.sum(Booking.persons), 0))
            .where(
                Booking.excursion_id == excursion_id,
                Booking.excursion_date >= start_date,
                Booking.excursion_date <= end_date,
                Booking.status != BookingStatus.canceled,
            )
            .group_by(Booking.excursion_date)
        )
        result = await self.session.execute(stmt)
        return {row[0]: int(row[1]) for row in result.all()}
