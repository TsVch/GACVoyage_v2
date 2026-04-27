from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Excursion
from db.schemas import ExcursionCreate, ExcursionUpdate


class ExcursionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_active(self) -> list[Excursion]:
        result = await self.session.execute(select(Excursion).where(Excursion.is_active.is_(True)))
        return list(result.scalars().all())

    async def list_all(self) -> list[Excursion]:
        result = await self.session.execute(select(Excursion).order_by(Excursion.created_at.desc()))
        return list(result.scalars().all())

    async def get(self, excursion_id: int) -> Excursion | None:
        return await self.session.get(Excursion, excursion_id)

    async def create(self, payload: ExcursionCreate) -> Excursion:
        excursion = Excursion(**payload.model_dump())
        self.session.add(excursion)
        await self.session.flush()
        return excursion

    async def update(self, excursion: Excursion, payload: ExcursionUpdate) -> Excursion:
        for key, value in payload.model_dump(exclude_none=True).items():
            setattr(excursion, key, value)
        await self.session.flush()
        return excursion

    async def delete(self, excursion: Excursion) -> None:
        await self.session.delete(excursion)
        await self.session.flush()
