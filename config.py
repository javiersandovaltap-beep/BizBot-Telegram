import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit(
        "BOT_TOKEN is not set. "
        "Configure it in .env (see .env.example for reference)."
    )

ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "0").split(",") if x.strip()]
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "Nuestro Negocio")
BUSINESS_CONTACT = os.getenv("BUSINESS_CONTACT", "contacto@empresa.com")
DB_PATH = "data/bizbot.db"
