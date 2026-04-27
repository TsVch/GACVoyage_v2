from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Excursion
from db.repositories.excursion_repository import ExcursionRepository


class ExcursionService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = ExcursionRepository(session)

    async def list_active(self) -> list[Excursion]:
        return await self.repo.list_active()

    async def list_all(self) -> list[Excursion]:
        return await self.repo.list_all()

    async def get(self, excursion_id: int) -> Excursion | None:
        return await self.repo.get(excursion_id)
