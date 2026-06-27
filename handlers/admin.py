from telegram import Update
from telegram.ext import ContextTypes
from telegram.helpers import escape_markdown
from database import get_open_tickets, close_ticket
from config import ADMIN_IDS


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


async def admin_panel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ No tienes permisos de administrador.")
        return

    tickets = get_open_tickets()
    if not tickets:
        await update.message.reply_text("✅ No hay tickets abiertos.")
        return

    response = f"📋 *Tickets abiertos: {len(tickets)}*\n\n"
    for t in tickets[:10]:
        safe_id = escape_markdown(str(t["id"]), version=2)
        safe_uid = escape_markdown(str(t["user_id"]), version=2)
        safe_msg = escape_markdown(t["mensaje"][:80], version=2)
        response += f"🎫 #{safe_id} (user: {safe_uid})\n{safe_msg}...\n\n"
    response += "Para cerrar: `/cerrar <id_ticket>`"

    await update.message.reply_text(response, parse_mode="MarkdownV2")


async def cerrar_ticket(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Sin permisos.")
        return

    if not ctx.args:
        await update.message.reply_text("Uso: /cerrar <id_ticket>")
        return

    try:
        ticket_id = int(ctx.args[0])
    except ValueError:
        await update.message.reply_text(
            f"⚠️ El ID del ticket debe ser un número. "
            f"Recibí: '{ctx.args[0]}'\n"
            f"Uso: /cerrar <id_ticket>"
        )
        return

    close_ticket(ticket_id)
    await update.message.reply_text(f"✅ Ticket #{ticket_id} cerrado.")
