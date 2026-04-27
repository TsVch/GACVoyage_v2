from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="About us"), KeyboardButton(text="Choose excursion")],
            [KeyboardButton(text="FAQ"), KeyboardButton(text="Reviews")],
            [KeyboardButton(text="Contact support")],
        ],
        resize_keyboard=True,
    )
