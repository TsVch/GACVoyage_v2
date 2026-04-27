import asyncio

from aiogram import Bot, Dispatcher

from bot.handlers.booking import router as booking_router
from bot.handlers.common import router as common_router
from config.settings import get_settings


async def main() -> None:
    settings = get_settings()
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    dp.include_router(common_router)
    dp.include_router(booking_router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
