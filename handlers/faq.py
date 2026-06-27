import json
import os
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import BASE_DIR


# Pattern: faq_<digits> or faq_back
FAQ_CALLBACK_PATTERN = re.compile(r"^faq_(\d+|back)$")


# Module-level cache for FAQs. Invalidated when faqs.json mtime changes.
_FAQS_CACHE = None
_FAQS_MTIME = None


def load_faqs():
    """Load FAQs from faqs.json, with mtime-based cache.

    The cache avoids re-reading the file on every call. The mtime check
    ensures that if the file is modified at runtime (e.g. by an admin
    editing it), the cache is invalidated and the new content is loaded
    on the next call.

    The path to faqs.json is absolute (BASE_DIR from config), so the
    bot works regardless of the CWD from which it is invoked.
    """
    global _FAQS_CACHE, _FAQS_MTIME
    faqs_path = os.path.join(BASE_DIR, "faqs.json")
    current_mtime = os.path.getmtime(faqs_path)
    if _FAQS_CACHE is None or _FAQS_MTIME != current_mtime:
        with open(faqs_path, "r", encoding="utf-8") as f:
            _FAQS_CACHE = json.load(f)
        _FAQS_MTIME = current_mtime
    return _FAQS_CACHE


async def faq_menu(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    faqs = load_faqs()
    keyboard = [[InlineKeyboardButton(f"❓ {faq['pregunta'][:40]}...",
                                       callback_data=f"faq_{faq['id']}")]
                for faq in faqs]
    keyboard.append([InlineKeyboardButton("🔙 Volver", callback_data="faq_back")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "📋 *Preguntas Frecuentes*\nSelecciona una pregunta:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )


async def faq_answer(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Validate callback_data format before parsing
    if not FAQ_CALLBACK_PATTERN.match(query.data):
        await query.edit_message_text(
            "⚠️ Opción no válida. Usa /faq para ver las preguntas frecuentes."
        )
        return

    if query.data == "faq_back":
        await query.edit_message_text("Puedes usar /help para ver todos los comandos.")
        return

    try:
        faq_id = int(query.data.split("_")[1])
    except (ValueError, IndexError):
        await query.edit_message_text(
            "⚠️ No pude identificar la pregunta seleccionada. "
            "Usa /faq para volver a empezar."
        )
        return

    faqs = load_faqs()
    faq = next((f for f in faqs if f["id"] == faq_id), None)

    if faq:
        await query.edit_message_text(
            f"❓ *{faq['pregunta']}*\n\n✅ {faq['respuesta']}",
            parse_mode="Markdown"
        )
    else:
        await query.edit_message_text(
            f"⚠️ La pregunta #{faq_id} no existe. "
            "Usa /faq para ver las preguntas disponibles."
        )
