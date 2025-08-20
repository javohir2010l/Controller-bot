from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_superadmin_keyboard():
    """Super Admin uchun reply keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Admin qo'shish"), KeyboardButton(text="➖ Admin o'chirish")],
            [KeyboardButton(text="📋 Adminlar ro'yxati")],
            [KeyboardButton(text="⚙ Sozlamalar")]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )
    return keyboard
