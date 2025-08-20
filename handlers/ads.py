from aiogram import Router
from aiogram.types import Message
from database import db
import logging
import random

router = Router()
logger = logging.getLogger(__name__)

async def send_ads_to_channels(bot):
    """Barcha kanallarga reklamalarni yuborish"""
    try:
        # Kanallar va reklamalarni olish
        channels = await db.get_channels()
        ads = await db.get_ads()
        
        if not channels:
            logger.info("Kanallar yo'q, reklama yuborilmadi")
            return
        
        if not ads:
            logger.info("Reklamalar yo'q, hech narsa yuborilmadi")
            return
        
        # Tasodifiy reklama tanlash
        selected_ad = random.choice(ads)
        ad_id, ad_text, media_file_id = selected_ad
        
        success_count = 0
        error_count = 0
        
        # Har bir kanalga reklama yuborish
        for channel_id, channel_name in channels:
            try:
                if media_file_id:
                    # Media bilan reklama yuborish
                    await bot.send_photo(
                        chat_id=channel_id,
                        photo=media_file_id,
                        caption=ad_text
                    )
                else:
                    # Faqat matn yuborish
                    await bot.send_message(
                        chat_id=channel_id,
                        text=ad_text
                    )
                
                success_count += 1
                logger.info(f"Reklama yuborildi: {channel_id}")
                
            except Exception as e:
                error_count += 1
                logger.error(f"Kanalga reklama yuborishda xatolik {channel_id}: {e}")
        
        logger.info(f"Reklama yuborish yakunlandi. Muvaffaqiyatli: {success_count}, Xatolik: {error_count}")
        
    except Exception as e:
        logger.error(f"Reklama yuborishda umumiy xatolik: {e}")
