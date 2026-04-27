from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from admin.deps import get_session
from db.schemas import BlockedDateCreate
from db.repositories.blocked_date_repository import BlockedDateRepository

router = APIRouter(prefix="/blocked-dates", tags=["blocked-dates"])


@router.post("")
async def block_date(payload: BlockedDateCreate, session: AsyncSession = Depends(get_session)):
    repo = BlockedDateRepository(session)
    item = await repo.create(payload)
    await session.commit()
    return item


@router.delete("/{excursion_id}/{blocked_date}")
async def unblock_date(excursion_id: int, blocked_date: date, session: AsyncSession = Depends(get_session)):
    repo = BlockedDateRepository(session)
    ok = await repo.remove(excursion_id, blocked_date)
    await session.commit()
    return {"unblocked": ok}
