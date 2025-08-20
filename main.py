import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Konfiguratsiya va modullarni import qilish
from config import BOT_TOKEN
from database import db
from utils.scheduler import init_scheduler, start_ad_scheduler

# Handler routerlarni import qilish
from handlers import start, admin, superadmin, ads

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """Asosiy bot ishga tushirish funksiyasi"""
    
    # Bot tokenini tekshirish
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN topilmadi! .env faylni tekshiring.")
        return
    
    # Bot va Dispatcher yaratish
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Ma'lumotlar bazasini ishga tushirish
    await db.init_db()
    logger.info("Ma'lumotlar bazasi tayyor")
    
    # Scheduler ni ishga tushirish
    init_scheduler(bot)
    await start_ad_scheduler()
    
    # Routerlarni ro'yxatdan o'tkazish
    dp.include_router(start.router)
    dp.include_router(superadmin.router)
    dp.include_router(admin.router)
    dp.include_router(ads.router)
    
    logger.info("Bot ishga tushirilmoqda...")
    
    try:
        # Botni ishga tushirish
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Bot to'xtatilmoqda...")
    finally:
        # Resurslarni tozalash
        from utils.scheduler import stop_scheduler
        stop_scheduler()
        await bot.session.close()
        logger.info("Bot to'xtatildi")

if __name__ == "__main__":
    asyncio.run(main())
