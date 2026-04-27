from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from admin.deps import get_session
from db.schemas import ExcursionCreate, ExcursionUpdate
from db.repositories.excursion_repository import ExcursionRepository

router = APIRouter(prefix="/excursions", tags=["excursions"])


@router.get("")
async def list_excursions(session: AsyncSession = Depends(get_session)):
    return await ExcursionRepository(session).list_all()


@router.post("")
async def create_excursion(payload: ExcursionCreate, session: AsyncSession = Depends(get_session)):
    repo = ExcursionRepository(session)
    item = await repo.create(payload)
    await session.commit()
    return item


@router.put("/{excursion_id}")
async def update_excursion(excursion_id: int, payload: ExcursionUpdate, session: AsyncSession = Depends(get_session)):
    repo = ExcursionRepository(session)
    item = await repo.get(excursion_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Excursion not found")
    updated = await repo.update(item, payload)
    await session.commit()
    return updated


@router.delete("/{excursion_id}")
async def delete_excursion(excursion_id: int, session: AsyncSession = Depends(get_session)):
    repo = ExcursionRepository(session)
    item = await repo.get(excursion_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Excursion not found")
    await repo.delete(item)
    await session.commit()
    return {"status": "deleted"}
