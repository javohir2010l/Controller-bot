import os
from dotenv import load_dotenv

# .env fayldan ma'lumotlarni yuklash
load_dotenv()

# Bot konfiguratsiyasi
BOT_TOKEN = os.getenv("BOT_TOKEN")
SUPERADMIN_ID = int(os.getenv("SUPERADMIN_ID", 0))

# Ma'lumotlar bazasi fayli
DATABASE_PATH = "bot_database.db"

# Reklama yuborish standart intervali (soatda)
DEFAULT_INTERVAL = 1
