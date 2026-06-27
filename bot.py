import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from config import BOT_TOKEN, BUSINESS_NAME
from database import init_db
from handlers.start import start, help_cmd, contacto
from handlers.faq import faq_menu, faq_answer
from handlers.tickets import open_ticket, check_status
from handlers.admin import admin_panel, cerrar_ticket
from scheduler import setup_scheduler

# Configure logging: level INFO, format includes timestamp, level, message
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


async def error_handler(update: object, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    """Log unhandled exceptions raised in handlers."""
    logger.error(
        "Unhandled exception while processing update %s",
        update,
        exc_info=ctx.error,
    )
    # If we have an Update with effective_chat, try to notify the user
    if isinstance(update, Update) and update.effective_chat:
        try:
            await update.effective_chat.send_message(
                "⚠️ Ocurrió un error procesando tu solicitud. "
                "El equipo ha sido notificado. Intenta nuevamente."
            )
        except Exception:
            # If we cannot notify the user, just log it (do not mask the original error)
            logger.exception("Failed to notify user about the error")


def main():
    init_db()
    logger.info("%s Bot starting...", BUSINESS_NAME)

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start",    start))
    app.add_handler(CommandHandler("help",     help_cmd))
    app.add_handler(CommandHandler("faq",      faq_menu))
    app.add_handler(CommandHandler("ticket",   open_ticket))
    app.add_handler(CommandHandler("estado",   check_status))
    app.add_handler(CommandHandler("contacto", contacto))
    app.add_handler(CommandHandler("admin",    admin_panel))
    app.add_handler(CommandHandler("cerrar",   cerrar_ticket))
    app.add_handler(CallbackQueryHandler(faq_answer, pattern="^faq_"))

    # Register global error handler
    app.add_error_handler(error_handler)

    # Setup scheduler (auto-close old tickets every 24h)
    setup_scheduler(app)

    logger.info("Handlers registered. Listening for messages...")
    app.run_polling()


if __name__ == "__main__":
    main()
