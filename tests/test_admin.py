"""Tests for handlers/admin.py"""
import os
import sys
from unittest.mock import MagicMock, AsyncMock, patch

import pytest
from telegram import Update
from telegram.ext import ContextTypes
from telegram.helpers import escape_markdown

# Make sure project root is on sys.path
tests_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(tests_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from handlers.admin import is_admin, admin_panel, cerrar_ticket


def make_update(user_id=123, username="alice", first_name="Alice"):
    """Create a mock Update object with effective_user and message.reply_text."""
    update = MagicMock(spec=Update)
    update.effective_user.id = user_id
    update.effective_user.username = username
    update.effective_user.first_name = first_name
    update.message.reply_text = AsyncMock()
    return update


def make_context(args=None):
    """Create a mock ContextTypes.DEFAULT_TYPE."""
    ctx = MagicMock(spec=ContextTypes.DEFAULT_TYPE)
    ctx.args = args or []
    return ctx


def sample_ticket(ticket_id, user_id, message, fecha):
    """Helper to create a ticket dict as returned by get_open_tickets."""
    return {"id": ticket_id, "user_id": user_id, "mensaje": message, "fecha": fecha}


@pytest.mark.asyncio
async def test_is_admin_T1_returns_when_user_id_in_ADMIN_IDS(initialized_db):
    """T1: returns True when user_id is in ADMIN_IDS"""
    # Patch the ADMIN_IDS in the handlers.admin module where it is used
    with patch("handlers.admin.ADMIN_IDS", [123]):
        assert is_admin(123) is True


@pytest.mark.asyncio
async def test_is_admin_T2_returns_False_when_user_id_NOT_in_ADMIN_IDS(initialized_db):
    """T2: returns False when user_id is NOT in ADMIN_IDS"""
    with patch("handlers.admin.ADMIN_IDS", [456, 789]):
        assert is_admin(123) is False


@pytest.mark.asyncio
async def test_is_admin_T3_returns_False_for_user_id_0(initialized_db):
    """T3: returns False for user_id=0 (defensive: nobody has telegram_id=0)"""
    with patch("handlers.admin.ADMIN_IDS", [123, 456]):
        assert is_admin(0) is False


@pytest.mark.asyncio
async def test_admin_panel_T4_non_admin_user_replies_with_permission_denied(initialized_db):
    """T4: non-admin user -> replies with permission denied (contains "permisos")"""
    update = make_update(user_id=123)  # Not admin (admins are empty by default)
    context = make_context()

    await admin_panel(update, context)

    update.message.reply_text.assert_awaited_once()
    args, _ = update.message.reply_text.call_args
    message = args[0]
    assert "⛔ No tienes permisos de administrador." == message


@pytest.mark.asyncio
async def test_admin_panel_T5_admin_user_no_open_tickets_replies_no_tickets(initialized_db):
    """T5: admin user, no open tickets -> replies with 'No hay tickets abiertos.'"""
    # Make user 123 an admin by patching ADMIN_IDS in handlers.admin
    with patch("handlers.admin.ADMIN_IDS", [123]):
        # Mock get_open_tickets to return empty list
        with patch("handlers.admin.get_open_tickets", return_value=[]):
            update = make_update(user_id=123)
            context = make_context()

            await admin_panel(update, context)

            update.message.reply_text.assert_awaited_once()
            args, _ = update.message.reply_text.call_args
            message = args[0]
            assert "✅ No hay tickets abiertos." == message


@pytest.mark.asyncio
async def test_admin_panel_T6_admin_user_with_open_tickets_reply_contains_ticket_count(initialized_db):
    """T6: admin user, with open tickets -> reply contains ticket count"""
    with patch("handlers.admin.ADMIN_IDS", [123]):
        # Mock get_open_tickets to return 3 tickets
        tickets = [
            sample_ticket(1, 100, "msg1", "2026-01-01"),
            sample_ticket(2, 101, "msg2", "2026-01-02"),
            sample_ticket(3, 102, "msg3", "2026-01-03"),
        ]
        with patch("handlers.admin.get_open_tickets", return_value=tickets):
            update = make_update(user_id=123)
            context = make_context()

            await admin_panel(update, context)

            update.message.reply_text.assert_awaited_once()
            args, _ = update.message.reply_text.call_args
            message = args[0]
            assert "3" in message  # Should show the count


@pytest.mark.asyncio
async def test_admin_panel_T7_admin_user_with_open_tickets_reply_contains_ticket_ids(initialized_db):
    """T7: admin user, with open tickets -> reply contains ticket IDs"""
    with patch("handlers.admin.ADMIN_IDS", [123]):
        # Mock get_open_tickets to return two tickets
        tickets = [
            sample_ticket(10, 100, "msg1", "2026-01-01"),
            sample_ticket(25, 101, "msg2", "2026-01-02"),
        ]
        with patch("handlers.admin.get_open_tickets", return_value=tickets):
            update = make_update(user_id=123)
            context = make_context()

            await admin_panel(update, context)

            update.message.reply_text.assert_awaited_once()
            args, _ = update.message.reply_text.call_args
            message = args[0]
            # Should contain both ticket IDs
            assert "#10" in message
            assert "#25" in message


@pytest.mark.asyncio
async def test_admin_panel_T8_admin_user_with_open_tickets_reply_parse_mode_markdownv2(initialized_db):
    """T8: admin user, with open tickets -> reply called with parse_mode="MarkdownV2" (NOT "Markdown")"""
    with patch("handlers.admin.ADMIN_IDS", [123]):
        # Mock get_open_tickets to return one ticket
        tickets = [sample_ticket(1, 100, "msg", "2026-01-01")]
        with patch("handlers.admin.get_open_tickets", return_value=tickets):
            update = make_update(user_id=123)
            context = make_context()

            await admin_panel(update, context)

            update.message.reply_text.assert_awaited_once()
            args, kwargs = update.message.reply_text.call_args
            assert kwargs.get("parse_mode") == "MarkdownV2"


@pytest.mark.asyncio
async def test_admin_panel_T9_admin_user_with_open_tickets_reply_contains_escaped_messages(initialized_db):
    """T9: admin user, with open tickets -> reply contains escaped messages (B05: escape_markdown applied to ticket messages)"""
    with patch("handlers.admin.ADMIN_IDS", [123]):
        # Mock get_open_tickets to return a ticket with markdown characters
        original_msg = "*bold* _italic_ `code*"
        expected_msg_part = escape_markdown(original_msg, version=2)
        tickets = [sample_ticket(1, 100, original_msg, "2026-01-01")]
        with patch("handlers.admin.get_open_tickets", return_value=tickets):
            update = make_update(user_id=123)
            context = make_context()

            await admin_panel(update, context)

            update.message.reply_text.assert_awaited_once()
            args, _ = update.message.reply_text.call_args
            message = args[0]
            # Should contain the escaped version of the original message
            assert expected_msg_part in message
            # Should NOT contain the raw unescaped version (this would indicate escaping failed)
            assert original_msg not in message


@pytest.mark.asyncio
async def test_cerrar_ticket_T10_non_admin_user_replies_with_permission_denied(initialized_db):
    """T10: non-admin user -> replies with permission denied"""
    update = make_update(user_id=123)  # Not admin (admins are empty by default)
    context = make_context(args=["1"])

    await cerrar_ticket(update, context)

    update.message.reply_text.assert_awaited_once()
    args, _ = update.message.reply_text.call_args
    message = args[0]
    assert "⛔ Sin permisos." == message


@pytest.mark.asyncio
async def test_cerrar_ticket_T11_admin_user_no_args_replies_with_usage_hint(initialized_db):
    """T11: admin user, no args -> replies with usage hint ("Uso:")"""
    # Make user 123 an admin
    with patch("handlers.admin.ADMIN_IDS", [123]):
        update = make_update(user_id=123)
        context = make_context(args=[])  # No arguments

        await cerrar_ticket(update, context)

        update.message.reply_text.assert_awaited_once()
        args, _ = update.message.reply_text.call_args
        message = args[0]
        assert "Uso:" in message
        assert "/cerrar <id_ticket>" in message


@pytest.mark.asyncio
async def test_cerrar_ticket_T12_admin_user_non_numeric_arg_replies_with_error(initialized_db):
    """T12: admin user, non-numeric arg (e.g. "abc") -> replies with error (B03: try/except catches ValueError, mentions "numero")"""
    with patch("handlers.admin.ADMIN_IDS", [123]):
        update = make_update(user_id=123)
        context = make_context(args=["abc"])  # Non-numeric

        await cerrar_ticket(update, context)

        update.message.reply_text.assert_awaited_once()
        args, _ = update.message.reply_text.call_args
        message = args[0]
        # Check that the error message contains the expected Spanish text
        assert "El ID del ticket debe ser un número." in message
        assert "Recibí: 'abc'" in message
        assert "Uso: /cerrar <id_ticket>" in message


@pytest.mark.asyncio
async def test_cerrar_ticket_T13_admin_user_valid_numeric_arg_calls_close_ticket_with_correct_ticket_id(initialized_db):
    """T13: admin user, valid numeric arg -> calls close_ticket with correct ticket_id"""
    with patch("handlers.admin.ADMIN_IDS", [123]):
        update = make_update(user_id=123)
        context = make_context(args=["42"])

        # Mock close_ticket to verify it's called with the right argument
        with patch("handlers.admin.close_ticket") as mock_close:
            await cerrar_ticket(update, context)

            mock_close.assert_called_once_with(42)  # Should be called with integer 42


@pytest.mark.asyncio
async def test_cerrar_ticket_T14_admin_user_valid_numeric_arg_reply_confirms_closure(initialized_db):
    """T14: admin user, valid numeric arg -> reply confirms closure (contains "cerrado")"""
    with patch("handlers.admin.ADMIN_IDS", [123]):
        update = make_update(user_id=123)
        context = make_context(args=["99"])

        # We don't need to mock close_ticket for this test, but we can to avoid DB side effects
        with patch("handlers.admin.close_ticket"):
            await cerrar_ticket(update, context)

            update.message.reply_text.assert_awaited_once()
            args, _ = update.message.reply_text.call_args
            message = args[0]
            assert "✅ Ticket #99 cerrado." == message