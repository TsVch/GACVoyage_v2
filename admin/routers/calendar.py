from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from admin.deps import get_session
from services.availability_service import AvailabilityService

router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get("/{excursion_id}")
async def occupancy(excursion_id: int, days: int = 30, session: AsyncSession = Depends(get_session)):
    return await AvailabilityService(session).calendar(excursion_id=excursion_id, days=days)
