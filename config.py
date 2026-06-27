import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN       = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit(
        "BOT_TOKEN is not set. "
        "Configure it in .env (see .env.example for reference)."
    )

# Parse ADMIN_IDS as a list of integers.
# If ADMIN_IDS env var is missing or empty, return [] (no admins).
# This is explicit: empty config = no admins, not [0].
_admin_ids_raw = os.getenv("ADMIN_IDS", "").strip()
ADMIN_IDS = [int(x) for x in _admin_ids_raw.split(",") if x.strip()] if _admin_ids_raw else []

BUSINESS_NAME   = os.getenv("BUSINESS_NAME", "Nuestro Negocio")
BUSINESS_CONTACT = os.getenv("BUSINESS_CONTACT", "contacto@empresa.com")

# Absolute path to the project's data/ directory, computed relative
# to this file (config.py). Ensures the DB is always created in the
# project's data/ directory regardless of the CWD where the bot is
# invoked from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "data", "bizbot.db")

# Number of days before a ticket is auto-closed by the scheduler.
# Default: 7 days. Set TICKET_AUTO_CLOSE_DAYS in .env to override.
# Set to 0 to disable auto-close (the scheduler job will be a no-op).
TICKET_AUTO_CLOSE_DAYS = int(os.getenv("TICKET_AUTO_CLOSE_DAYS", "7"))
