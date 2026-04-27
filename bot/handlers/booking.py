from datetime import date

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.states import BookingFSM
from db.models import PaymentMethod
from db.session import SessionLocal
from pdf.contract_generator import ContractGenerator
from services.availability_service import AvailabilityService
from services.booking_service import BookingError, BookingService
from services.excursion_service import ExcursionService

router = Router(name="booking")


def _make_excursion_kb(items: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=title, callback_data=f"ex:{item_id}")] for item_id, title in items]
    )


def _make_calendar_kb(excursion_id: int, dates: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=label, callback_data=f"dt:{excursion_id}:{iso_date}")]
        for iso_date, label in dates
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows[:10])


@router.message(F.text == "Choose excursion")
async def choose_excursion(message: Message, state: FSMContext) -> None:
    async with SessionLocal() as session:
        excursions = await ExcursionService(session).list_active()
    if not excursions:
        await message.answer("No active excursions right now.")
        return

    await state.set_state(BookingFSM.selecting_excursion)
    items = [(exc.id, exc.title) for exc in excursions]
    await message.answer("Select excursion:", reply_markup=_make_excursion_kb(items))


@router.callback_query(F.data.startswith("ex:"))
async def pick_date(callback: CallbackQuery, state: FSMContext) -> None:
    excursion_id = int(callback.data.split(":")[1])
    async with SessionLocal() as session:
        calendar = await AvailabilityService(session).calendar(excursion_id, days=20)
    available = [(str(day.date), f"{day.date} {day.status} ({day.seats_left} left)") for day in calendar]
    await state.update_data(excursion_id=excursion_id)
    await state.set_state(BookingFSM.selecting_date)
    await callback.message.answer("Pick a date:", reply_markup=_make_calendar_kb(excursion_id, available))
    await callback.answer()


@router.callback_query(F.data.startswith("dt:"))
async def pick_name(callback: CallbackQuery, state: FSMContext) -> None:
    _, excursion_id, iso_date = callback.data.split(":")
    await state.update_data(excursion_id=int(excursion_id), excursion_date=iso_date)
    await state.set_state(BookingFSM.entering_name)
    await callback.message.answer("Enter your full name:")
    await callback.answer()


@router.message(BookingFSM.entering_name)
async def ask_phone(message: Message, state: FSMContext) -> None:
    await state.update_data(full_name=message.text)
    await state.set_state(BookingFSM.entering_phone)
    await message.answer("Enter your phone:")


@router.message(BookingFSM.entering_phone)
async def ask_persons(message: Message, state: FSMContext) -> None:
    await state.update_data(phone=message.text)
    await state.set_state(BookingFSM.entering_persons)
    await message.answer("Number of persons:")


@router.message(BookingFSM.entering_persons)
async def ask_consent(message: Message, state: FSMContext) -> None:
    if not message.text or not message.text.isdigit():
        await message.answer("Please enter a number.")
        return
    await state.update_data(persons=int(message.text))
    await state.set_state(BookingFSM.consent)
    await message.answer("Type YES to accept data processing consent")


@router.message(BookingFSM.consent)
async def ask_signature(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip().upper() != "YES":
        await message.answer("Consent is required. Type YES.")
        return
    await state.update_data(consent_accepted=True)
    await state.set_state(BookingFSM.signature)
    await message.answer("Enter signature text (or type '-')")


@router.message(BookingFSM.signature)
async def ask_payment(message: Message, state: FSMContext) -> None:
    signature = None if (message.text or "").strip() == "-" else message.text
    await state.update_data(signature_text=signature)
    await state.set_state(BookingFSM.payment)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Cash", callback_data="pay:cash")],
            [InlineKeyboardButton(text="Mock gateway", callback_data="pay:mock_gateway")],
        ]
    )
    await message.answer("Choose payment method", reply_markup=kb)


@router.callback_query(F.data.startswith("pay:"))
async def finalize_booking(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    method = callback.data.split(":")[1]

    try:
        async with SessionLocal() as session:
            service = BookingService(session)
            booking = await service.create_booking(
                telegram_id=callback.from_user.id,
                full_name=data["full_name"],
                phone=data["phone"],
                excursion_id=data["excursion_id"],
                excursion_date=date.fromisoformat(data["excursion_date"]),
                persons=data["persons"],
                consent_accepted=data["consent_accepted"],
                signature_text=data.get("signature_text"),
                payment_method=PaymentMethod(method),
            )
            booking = await service.booking_repo.get(booking.id)  # reload with relations
        if booking is None:
            raise BookingError("Booking not found after creation")
        contract_path = ContractGenerator().generate(booking)
    except BookingError as exc:
        await callback.message.answer(f"Booking error: {exc}")
        await callback.answer()
        return

    await callback.message.answer(f"Booking #{booking.id} created successfully.")
    await callback.message.answer_document(document=FSInputFile(str(contract_path)))
    await state.clear()
    await callback.answer()
