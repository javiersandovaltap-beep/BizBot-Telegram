import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN       = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit(
        "BOT_TOKEN is not set. "
        "Configure it in .env (see .env.example for reference)."
    )

ADMIN_IDS       = [int(x) for x in os.getenv("ADMIN_IDS", "0").split(",") if x.strip()]
BUSINESS_NAME   = os.getenv("BUSINESS_NAME", "Nuestro Negocio")
BUSINESS_CONTACT = os.getenv("BUSINESS_CONTACT", "contacto@empresa.com")

# Absolute path to the project's data/ directory, computed relative
# to this file (config.py). Ensures the DB is always created in the
# project's data/ directory regardless of the CWD where the bot is
# invoked from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "data", "bizbot.db")
