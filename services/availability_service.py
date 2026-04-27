from datetime import date, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from db.schemas import OccupancyItem
from db.repositories.blocked_date_repository import BlockedDateRepository
from db.repositories.booking_repository import BookingRepository
from services.excursion_service import ExcursionService


class AvailabilityService:
    def __init__(self, session: AsyncSession) -> None:
        self.booking_repo = BookingRepository(session)
        self.blocked_repo = BlockedDateRepository(session)
        self.excursion_service = ExcursionService(session)

    async def calendar(self, excursion_id: int, days: int = 30) -> list[OccupancyItem]:
        excursion = await self.excursion_service.get(excursion_id)
        if excursion is None:
            return []

        start = date.today()
        end = start + timedelta(days=days)

        loads = await self.booking_repo.date_loads(excursion_id, start, end)
        blocked = {
            item.blocked_date: item
            for item in await self.blocked_repo.list_range(excursion_id, start, end)
        }

        result: list[OccupancyItem] = []
        for idx in range(days + 1):
            day = start + timedelta(days=idx)
            seats_taken = loads.get(day, 0)
            seats_left = max(excursion.max_people - seats_taken, 0)
            status = self._status(day, seats_left, excursion.max_people, blocked)
            result.append(
                OccupancyItem(date=day, status=status, seats_taken=seats_taken, seats_left=seats_left)
            )
        return result

    @staticmethod
    def _status(day: date, seats_left: int, max_people: int, blocked: dict[date, object]) -> str:
        if day in blocked:
            return "⚫ blocked"
        if seats_left == 0:
            return "🔴 fully booked"
        if seats_left <= max(1, int(max_people * 0.3)):
            return "🟡 limited seats"
        return "🟢 available"
