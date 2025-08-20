from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from config import SUPERADMIN_ID
from database import db
from keyboards.admin_kb import get_admin_keyboard
from keyboards.superadmin_kb import get_superadmin_keyboard

router = Router()

@router.message(CommandStart())
async def start_command(message: Message):
    """Start komandasi va rol tekshirish"""
    user_id = message.from_user.id
    
    # Super Admin tekshirish
    if user_id == SUPERADMIN_ID:
        await message.answer(
            "🔥 Assalomu alaykum, Super Admin!\n"
            "Siz barcha funksiyalardan foydalanishingiz mumkin.",
            reply_markup=get_superadmin_keyboard()
        )
        return
    
    # Admin tekshirish
    if await db.is_admin(user_id):
        await message.answer(
            "👋 Assalomu alaykum, Admin!\n"
            "Reklama boshqaruv paneliga xush kelibsiz.",
            reply_markup=get_admin_keyboard()
        )
        return
    
    # Oddiy foydalanuvchi
    await message.answer(
        "❌ Kechirasiz, sizga bu botdan foydalanish uchun ruxsat yo'q.\n"
        "Agar admin bo'lishni istasangiz, super admin bilan bog'laning."
    )
