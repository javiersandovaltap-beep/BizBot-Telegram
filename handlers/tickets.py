from telegram import Update
from telegram.ext import ContextTypes
from telegram.helpers import escape_markdown
from database import create_ticket, get_last_ticket


async def open_ticket(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user    = update.effective_user
    message = " ".join(ctx.args)

    if not message:
        await update.message.reply_text(
            "⚠️ Por favor escribe tu consulta:\n"
            "Ejemplo: `/ticket No puedo acceder a mi cuenta`",
            parse_mode="Markdown"
        )
        return

    ticket_id = create_ticket(user.id, message)
    safe_message = escape_markdown(message, version=2)
    safe_id = escape_markdown(str(ticket_id), version=2)
    await update.message.reply_text(
        f"✅ *Ticket #{safe_id} creado exitosamente*\n\n"
        f"📝 Consulta: {safe_message}\n"
        f"📊 Estado: Abierto\n\n"
        "Te responderemos a la brevedad. Usa /estado para seguir tu ticket.",
        parse_mode="MarkdownV2"
    )


async def check_status(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ticket = get_last_ticket(update.effective_user.id)
    if not ticket:
        await update.message.reply_text(
            "No tienes tickets registrados.\nUsa /ticket para abrir uno."
        )
        return

    emoji = "🟢" if ticket["estado"] == "cerrado" else "🟡"
    safe_id = escape_markdown(str(ticket["id"]), version=2)
    safe_msg = escape_markdown(ticket["mensaje"], version=2)
    safe_state = escape_markdown(ticket["estado"].capitalize(), version=2)
    safe_date = escape_markdown(ticket["fecha"], version=2)
    await update.message.reply_text(
        f"🎫 *Tu último ticket:*\n\n"
        f"🆔 Ticket #{safe_id}\n"
        f"📝 {safe_msg}\n"
        f"{emoji} Estado: *{safe_state}*\n"
        f"📅 Creado: {safe_date}",
        parse_mode="MarkdownV2"
    )
