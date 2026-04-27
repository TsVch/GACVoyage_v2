from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from admin.deps import get_session
from db.repositories.booking_repository import BookingRepository

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("")
async def list_bookings(session: AsyncSession = Depends(get_session)):
    return await BookingRepository(session).list_all()
