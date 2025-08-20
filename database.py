import aiosqlite
from config import DATABASE_PATH
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.db_path = DATABASE_PATH
    
    async def init_db(self):
        """Ma'lumotlar bazasini yaratish va jadvallarni sozlash"""
        async with aiosqlite.connect(self.db_path) as db:
            # Adminlar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS admins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tg_id INTEGER UNIQUE NOT NULL
                )
            """)
            
            # Kanallar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS channels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    channel_id TEXT UNIQUE NOT NULL,
                    channel_name TEXT
                )
            """)
            
            # Reklamalar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS ads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    media TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Sozlamalar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY,
                    interval INTEGER DEFAULT 1
                )
            """)
            
            # Standart sozlamalarni qo'shish
            await db.execute("INSERT OR IGNORE INTO settings (id, interval) VALUES (1, 1)")
            await db.commit()
            
        logger.info("Ma'lumotlar bazasi muvaffaqiyatli yaratildi")
    
    # Admin boshqaruvi
    async def add_admin(self, tg_id: int) -> bool:
        """Admin qo'shish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("INSERT INTO admins (tg_id) VALUES (?)", (tg_id,))
                await db.commit()
                return True
        except aiosqlite.IntegrityError:
            return False
    
    async def remove_admin(self, tg_id: int) -> bool:
        """Admin o'chirish"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("DELETE FROM admins WHERE tg_id = ?", (tg_id,))
            await db.commit()
            return cursor.rowcount > 0
    
    async def get_admins(self) -> list:
        """Barcha adminlar ro'yxati"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT tg_id FROM admins")
            return [row[0] for row in await cursor.fetchall()]
    
    async def is_admin(self, tg_id: int) -> bool:
        """Foydalanuvchi admin ekanligini tekshirish"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT 1 FROM admins WHERE tg_id = ?", (tg_id,))
            return await cursor.fetchone() is not None
    
    # Kanal boshqaruvi
    async def add_channel(self, channel_id: str, channel_name: str = None) -> bool:
        """Kanal qo'shish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("INSERT INTO channels (channel_id, channel_name) VALUES (?, ?)", 
                                (channel_id, channel_name))
                await db.commit()
                return True
        except aiosqlite.IntegrityError:
            return False
    
    async def remove_channel(self, channel_id: str) -> bool:
        """Kanal o'chirish"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("DELETE FROM channels WHERE channel_id = ?", (channel_id,))
            await db.commit()
            return cursor.rowcount > 0
    
    async def get_channels(self) -> list:
        """Barcha kanallar ro'yxati"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT channel_id, channel_name FROM channels")
            return await cursor.fetchall()
    
    # Reklama boshqaruvi
    async def add_ad(self, text: str, media: str = None) -> bool:
        """Reklama qo'shish"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("INSERT INTO ads (text, media) VALUES (?, ?)", (text, media))
            await db.commit()
            return True
    
    async def remove_ad(self, ad_id: int) -> bool:
        """Reklama o'chirish"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("DELETE FROM ads WHERE id = ?", (ad_id,))
            await db.commit()
            return cursor.rowcount > 0
    
    async def get_ads(self) -> list:
        """Barcha reklamalar ro'yxati"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT id, text, media FROM ads")
            return await cursor.fetchall()
    
    # Sozlamalar boshqaruvi
    async def set_interval(self, interval: int) -> bool:
        """Reklama yuborish intervalini o'rnatish"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE settings SET interval = ? WHERE id = 1", (interval,))
            await db.commit()
            return True
    
    async def get_interval(self) -> int:
        """Joriy intervalni olish"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT interval FROM settings WHERE id = 1")
            result = await cursor.fetchone()
            return result[0] if result else 1

# Global database instance
db = Database()
