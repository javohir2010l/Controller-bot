from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from handlers.ads import send_ads_to_channels
from database import db
import logging

logger = logging.getLogger(__name__)

# Global scheduler
scheduler = AsyncIOScheduler()
bot_instance = None

def init_scheduler(bot):
    """Scheduler ni ishga tushirish"""
    global bot_instance
    bot_instance = bot
    
    if not scheduler.running:
        scheduler.start()
        logger.info("Scheduler ishga tushirildi")

async def start_ad_scheduler():
    """Reklama yuborish schedulerni boshlash"""
    global bot_instance
    
    if bot_instance is None:
        logger.error("Bot instance topilmadi!")
        return
    
    # Avvalgi joblarni o'chirish
    scheduler.remove_all_jobs()
    
    # Joriy intervalni olish
    interval = await db.get_interval()
    
    # Yangi job qo'shish
    scheduler.add_job(
        send_ads_to_channels,
        trigger=IntervalTrigger(hours=interval),
        args=[bot_instance],
        id='send_ads',
        replace_existing=True
    )
    
    logger.info(f"Reklama scheduler ishga tushirildi. Interval: {interval} soat")

async def restart_scheduler():
    """Scheduler ni qayta ishga tushirish"""
    await start_ad_scheduler()
    logger.info("Scheduler qayta ishga tushirildi")

def stop_scheduler():
    """Scheduler ni to'xtatish"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler to'xtatildi")
