from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.keyboards.menu import main_menu

router = Router(name="common")


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Welcome to GAC Voyage Moscow excursions!", reply_markup=main_menu())


@router.message(lambda m: m.text == "About us")
async def about_us(message: Message) -> None:
    await message.answer("We organize auto excursions in Moscow with professional guides.")


@router.message(lambda m: m.text == "FAQ")
async def faq(message: Message) -> None:
    await message.answer("FAQ: choose excursion, date, and complete booking in a few steps.")


@router.message(lambda m: m.text == "Reviews")
async def reviews(message: Message) -> None:
    await message.answer("Reviews: 4.9/5 based on our latest customers.")


@router.message(lambda m: m.text == "Contact support")
async def support(message: Message) -> None:
    await message.answer("Support: @gac_support")
