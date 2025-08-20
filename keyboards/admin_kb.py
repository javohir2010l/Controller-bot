from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_admin_keyboard():
    """Admin uchun reply keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Kanal qo'shish"), KeyboardButton(text="➖ Kanal o'chirish")],
            [KeyboardButton(text="📋 Kanallar ro'yxati")],
            [KeyboardButton(text="📢 Reklama qo'shish"), KeyboardButton(text="❌ Reklama o'chirish")],
            [KeyboardButton(text="📋 Reklamalar ro'yxati")],
            [KeyboardButton(text="⏰ Intervalni sozlash")]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )
    return keyboard
