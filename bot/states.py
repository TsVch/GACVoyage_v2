from aiogram.fsm.state import State, StatesGroup


class BookingFSM(StatesGroup):
    selecting_excursion = State()
    selecting_date = State()
    entering_name = State()
    entering_phone = State()
    entering_persons = State()
    consent = State()
    signature = State()
    payment = State()
