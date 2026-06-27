from telegram import Update
from telegram.ext import ContextTypes
from config import BUSINESS_NAME, BUSINESS_CONTACT
from database import upsert_user


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    upsert_user(user.id, user.username or "", user.first_name or "")

    await update.message.reply_text(
        f"👋 ¡Hola, {user.first_name}! Bienvenido a *{BUSINESS_NAME}*\n\n"
        "Puedo ayudarte con:\n"
        "📋 /faq — Preguntas frecuentes\n"
        "🎫 /ticket — Abrir un ticket de soporte\n"
        "📊 /estado — Ver estado de tu ticket\n"
        "📞 /contacto — Información de contacto\n\n"
        "¿En qué te puedo ayudar?",
        parse_mode="Markdown"
    )


async def help_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "*Comandos disponibles:*\n\n"
        "/start — Inicio\n"
        "/faq — Preguntas frecuentes\n"
        "/ticket <mensaje> — Abrir ticket de soporte\n"
        "/estado — Estado de tu último ticket\n"
        "/contacto — Contacto directo\n",
        parse_mode="Markdown"
    )


async def contacto(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"*{BUSINESS_NAME}*\n\n"
        f"📞 Contacto: {BUSINESS_CONTACT}",
        parse_mode="Markdown"
    )
