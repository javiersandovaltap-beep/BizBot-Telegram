from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler
from config import BOT_TOKEN, BUSINESS_NAME
from database import init_db
from handlers.start import start, help_cmd, contacto
from handlers.faq import faq_menu, faq_answer
from handlers.tickets import open_ticket, check_status
from handlers.admin import admin_panel, cerrar_ticket


def main():
    init_db()
    print(f"🤖 {BUSINESS_NAME} Bot iniciado...")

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

    print("✅ Handlers registrados. Escuchando mensajes...")
    app.run_polling()


if __name__ == "__main__":
    main()
