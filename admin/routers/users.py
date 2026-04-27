from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from admin.deps import get_session
from db.repositories.user_repository import UserRepository

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
async def list_users(session: AsyncSession = Depends(get_session)):
    return await UserRepository(session).list_all()
