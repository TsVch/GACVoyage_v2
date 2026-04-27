from datetime import date

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import BlockedDate
from db.schemas import BlockedDateCreate


class BlockedDateRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: BlockedDateCreate) -> BlockedDate:
        item = BlockedDate(**payload.model_dump())
        self.session.add(item)
        await self.session.flush()
        return item

    async def remove(self, excursion_id: int, blocked_date: date) -> bool:
        stmt = select(BlockedDate).where(
            and_(BlockedDate.excursion_id == excursion_id, BlockedDate.blocked_date == blocked_date)
        )
        result = await self.session.execute(stmt)
        item = result.scalar_one_or_none()
        if item is None:
            return False
        await self.session.delete(item)
        await self.session.flush()
        return True

    async def get_date(self, excursion_id: int, blocked_date: date) -> BlockedDate | None:
        stmt = select(BlockedDate).where(
            and_(BlockedDate.excursion_id == excursion_id, BlockedDate.blocked_date == blocked_date)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_range(self, excursion_id: int, start_date: date, end_date: date) -> list[BlockedDate]:
        stmt = select(BlockedDate).where(
            BlockedDate.excursion_id == excursion_id,
            BlockedDate.blocked_date >= start_date,
            BlockedDate.blocked_date <= end_date,
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
