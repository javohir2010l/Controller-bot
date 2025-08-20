from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from functools import wraps
from config import SUPERADMIN_ID
from database import db

router = Router()

class AdminStates(StatesGroup):
    waiting_for_channel_id = State()
    waiting_for_remove_channel_id = State()
    waiting_for_ad_text = State()
    waiting_for_remove_ad_id = State()
    waiting_for_interval = State()

# Admin yoki Super Admin tekshirish
async def is_admin_or_superadmin(user_id: int) -> bool:
    return user_id == SUPERADMIN_ID or await db.is_admin(user_id)

def admin_required(func):
    @wraps(func)
    async def wrapper(message: Message, **kwargs):
        if not await is_admin_or_superadmin(message.from_user.id):
            await message.answer("❌ Bu funksiya faqat adminlar uchun!")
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

@router.message(F.text == "➕ Kanal qo'shish")
@admin_required
async def add_channel_start(message: Message, state: FSMContext):
    """Kanal qo'shish jarayonini boshlash"""
    await message.answer(
        "📢 Qo'shmoqchi bo'lgan kanalning ID sini yuboring:\n\n"
        "Masalan: @channel_username yoki -1001234567890"
    )
    await state.set_state(AdminStates.waiting_for_channel_id)

@router.message(AdminStates.waiting_for_channel_id)
@admin_required
async def add_channel_process(message: Message, state: FSMContext):
    """Kanal qo'shish jarayoni"""
    channel_id = message.text.strip()
    
    if await db.add_channel(channel_id, channel_id):
        await message.answer(f"✅ Kanal muvaffaqiyatli qo'shildi!\nKanal: {channel_id}")
    else:
        await message.answer("❌ Bu kanal allaqachon qo'shilgan!")
    
    await state.clear()

@router.message(F.text == "➖ Kanal o'chirish")
@admin_required
async def remove_channel_start(message: Message, state: FSMContext):
    """Kanal o'chirish jarayonini boshlash"""
    channels = await db.get_channels()
    
    if not channels:
        await message.answer("📋 Hozircha kanallar yo'q.")
        return
    
    channel_list = "📋 **Mavjud kanallar:**\n\n"
    for i, (channel_id, channel_name) in enumerate(channels, 1):
        channel_list += f"{i}. {channel_id}\n"
    
    channel_list += "\n🗑 O'chirmoqchi bo'lgan kanal ID sini yuboring:"
    
    await message.answer(channel_list, parse_mode="Markdown")
    await state.set_state(AdminStates.waiting_for_remove_channel_id)

@router.message(AdminStates.waiting_for_remove_channel_id)
@admin_required
async def remove_channel_process(message: Message, state: FSMContext):
    """Kanal o'chirish jarayoni"""
    channel_id = message.text.strip()
    
    if await db.remove_channel(channel_id):
        await message.answer(f"✅ Kanal muvaffaqiyatli o'chirildi!\nKanal: {channel_id}")
    else:
        await message.answer("❌ Bunday kanal topilmadi!")
    
    await state.clear()

@router.message(F.text == "📋 Kanallar ro'yxati")
@admin_required
async def list_channels(message: Message):
    """Kanallar ro'yxatini ko'rsatish"""
    channels = await db.get_channels()
    
    if not channels:
        await message.answer("📋 Hozircha kanallar yo'q.")
        return
    
    channel_list = "📢 **Kanallar ro'yxati:**\n\n"
    for i, (channel_id, channel_name) in enumerate(channels, 1):
        channel_list += f"{i}. {channel_id}\n"
    
    await message.answer(channel_list, parse_mode="Markdown")

@router.message(F.text == "📢 Reklama qo'shish")
@admin_required
async def add_ad_start(message: Message, state: FSMContext):
    """Reklama qo'shish jarayonini boshlash"""
    await message.answer(
        "📝 Reklama matnini yuboring:\n\n"
        "Siz matn, rasm, video yoki boshqa media yuborishingiz mumkin."
    )
    await state.set_state(AdminStates.waiting_for_ad_text)

@router.message(AdminStates.waiting_for_ad_text)
@admin_required
async def add_ad_process(message: Message, state: FSMContext):
    """Reklama qo'shish jarayoni"""
    ad_text = message.text or message.caption or "Media fayl"
    media_file_id = None
    
    # Media faylni tekshirish
    if message.photo:
        media_file_id = message.photo[-1].file_id
    elif message.video:
        media_file_id = message.video.file_id
    elif message.document:
        media_file_id = message.document.file_id
    elif message.animation:
        media_file_id = message.animation.file_id
    
    if await db.add_ad(ad_text, media_file_id):
        await message.answer("✅ Reklama muvaffaqiyatli qo'shildi!")
    else:
        await message.answer("❌ Reklama qo'shishda xatolik yuz berdi!")
    
    await state.clear()

@router.message(F.text == "❌ Reklama o'chirish")
@admin_required
async def remove_ad_start(message: Message, state: FSMContext):
    """Reklama o'chirish jarayonini boshlash"""
    ads = await db.get_ads()
    
    if not ads:
        await message.answer("📋 Hozircha reklamalar yo'q.")
        return
    
    ad_list = "📋 **Mavjud reklamalar:**\n\n"
    for ad_id, text, media in ads:
        preview = text[:50] + "..." if len(text) > 50 else text
        media_info = " (Media bilan)" if media else ""
        ad_list += f"{ad_id}. {preview}{media_info}\n"
    
    ad_list += "\n🗑 O'chirmoqchi bo'lgan reklama ID sini yuboring:"
    
    await message.answer(ad_list, parse_mode="Markdown")
    await state.set_state(AdminStates.waiting_for_remove_ad_id)

@router.message(AdminStates.waiting_for_remove_ad_id)
@admin_required
async def remove_ad_process(message: Message, state: FSMContext):
    """Reklama o'chirish jarayoni"""
    try:
        ad_id = int(message.text)
        
        if await db.remove_ad(ad_id):
            await message.answer(f"✅ Reklama muvaffaqiyatli o'chirildi!\nID: {ad_id}")
        else:
            await message.answer("❌ Bunday reklama topilmadi!")
        
        await state.clear()
    except ValueError:
        await message.answer("❌ Iltimos, to'g'ri reklama ID sini kiriting!")

@router.message(F.text == "📋 Reklamalar ro'yxati")
@admin_required
async def list_ads(message: Message):
    """Reklamalar ro'yxatini ko'rsatish"""
    ads = await db.get_ads()
    
    if not ads:
        await message.answer("📋 Hozircha reklamalar yo'q.")
        return
    
    ad_list = "📢 **Reklamalar ro'yxati:**\n\n"
    for ad_id, text, media in ads:
        preview = text[:100] + "..." if len(text) > 100 else text
        media_info = " 📎 (Media bilan)" if media else ""
        ad_list += f"**{ad_id}.** {preview}{media_info}\n\n"
    
    await message.answer(ad_list, parse_mode="Markdown")

@router.message(F.text == "⏰ Intervalni sozlash")
@admin_required
async def set_interval_start(message: Message, state: FSMContext):
    """Interval sozlash jarayonini boshlash"""
    current_interval = await db.get_interval()
    await message.answer(
        f"⏰ Joriy interval: {current_interval} soat\n\n"
        f"Yangi intervalni kiriting (soatlarda):"
    )
    await state.set_state(AdminStates.waiting_for_interval)

@router.message(AdminStates.waiting_for_interval)
@admin_required
async def set_interval_process(message: Message, state: FSMContext):
    """Interval sozlash jarayoni"""
    try:
        interval = int(message.text)
        
        if interval < 1:
            await message.answer("❌ Interval kamida 1 soat bo'lishi kerak!")
            return
        
        if interval > 168:  # 1 hafta
            await message.answer("❌ Interval 168 soatdan (1 hafta) ko'p bo'lmasligi kerak!")
            return
        
        if await db.set_interval(interval):
            await message.answer(f"✅ Interval muvaffaqiyatli o'rnatildi: {interval} soat")
            # Scheduler ni qayta ishga tushirish kerak
            from utils.scheduler import restart_scheduler
            await restart_scheduler()
        else:
            await message.answer("❌ Interval o'rnatishda xatolik yuz berdi!")
        
        await state.clear()
    except ValueError:
        await message.answer("❌ Iltimos, to'g'ri raqam kiriting!")
