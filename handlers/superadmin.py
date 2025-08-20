from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from functools import wraps
from config import SUPERADMIN_ID
from database import db

router = Router()

class SuperAdminStates(StatesGroup):
    waiting_for_admin_id = State()
    waiting_for_remove_admin_id = State()

def superadmin_only(func):
    @wraps(func)
    async def wrapper(message: Message, **kwargs):
        if message.from_user.id != SUPERADMIN_ID:
            await message.answer("❌ Bu funksiya faqat Super Admin uchun!")
            return
        
        # Only pass expected arguments to the handler function
        import inspect
        sig = inspect.signature(func)
        filtered_kwargs = {}
        
        for param_name in sig.parameters:
            if param_name in kwargs:
                filtered_kwargs[param_name] = kwargs[param_name]
        
        return await func(message, **filtered_kwargs)
    return wrapper

@router.message(F.text == "➕ Admin qo'shish")
@superadmin_only
async def add_admin_start(message: Message, state: FSMContext):
    """Admin qo'shish jarayonini boshlash"""
    await message.answer("👤 Qo'shmoqchi bo'lgan adminning Telegram ID sini yuboring:")
    await state.set_state(SuperAdminStates.waiting_for_admin_id)

@router.message(SuperAdminStates.waiting_for_admin_id)
@superadmin_only
async def add_admin_process(message: Message, state: FSMContext):
    """Admin qo'shish jarayoni"""
    try:
        admin_id = int(message.text)
        
        if admin_id == SUPERADMIN_ID:
            await message.answer("❌ Super Admin o'zini admin sifatida qo'sha olmaydi!")
            await state.clear()
            return
        
        if await db.add_admin(admin_id):
            await message.answer(f"✅ Admin muvaffaqiyatli qo'shildi!\nID: {admin_id}")
        else:
            await message.answer("❌ Bu foydalanuvchi allaqachon admin!")
        
        await state.clear()
    except ValueError:
        await message.answer("❌ Iltimos, to'g'ri Telegram ID kiriting (faqat raqamlar)!")

@router.message(F.text == "➖ Admin o'chirish")
@superadmin_only
async def remove_admin_start(message: Message, state: FSMContext):
    """Admin o'chirish jarayonini boshlash"""
    await message.answer("🗑 O'chirmoqchi bo'lgan adminning Telegram ID sini yuboring:")
    await state.set_state(SuperAdminStates.waiting_for_remove_admin_id)

@router.message(SuperAdminStates.waiting_for_remove_admin_id)
@superadmin_only
async def remove_admin_process(message: Message, state: FSMContext):
    """Admin o'chirish jarayoni"""
    try:
        admin_id = int(message.text)
        
        if await db.remove_admin(admin_id):
            await message.answer(f"✅ Admin muvaffaqiyatli o'chirildi!\nID: {admin_id}")
        else:
            await message.answer("❌ Bunday admin topilmadi!")
        
        await state.clear()
    except ValueError:
        await message.answer("❌ Iltimos, to'g'ri Telegram ID kiriting (faqat raqamlar)!")

@router.message(F.text == "📋 Adminlar ro'yxati")
@superadmin_only
async def list_admins(message: Message):
    """Adminlar ro'yxatini ko'rsatish"""
    admins = await db.get_admins()
    
    if not admins:
        await message.answer("📋 Hozircha adminlar yo'q.")
        return
    
    admin_list = "👥 **Adminlar ro'yxati:**\n\n"
    for i, admin_id in enumerate(admins, 1):
        admin_list += f"{i}. ID: `{admin_id}`\n"
    
    await message.answer(admin_list, parse_mode="Markdown")

@router.message(F.text == "⚙ Sozlamalar")
@superadmin_only
async def settings_menu(message: Message):
    """Sozlamalar menyusi"""
    interval = await db.get_interval()
    await message.answer(
        f"⚙ **Joriy sozlamalar:**\n\n"
        f"⏰ Reklama yuborish intervali: {interval} soat\n\n"
        f"Intervalni o'zgartirish uchun Admin panelidan foydalaning.",
        parse_mode="Markdown"
    )
