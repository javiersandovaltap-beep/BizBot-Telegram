"""Tests for handlers/tickets.py"""
import os
import sys
from unittest.mock import MagicMock, AsyncMock

import pytest
from telegram import Update
from telegram.ext import ContextTypes

# Make sure project root is on sys.path
tests_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(tests_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from handlers.tickets import open_ticket, check_status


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


@pytest.mark.asyncio
async def test_open_ticket_T1_empty_args_replies_with_usage(initialized_db):
    """T1: empty ctx.args → replies with usage hint (mentions /ticket)"""
    update = make_update()
    context = make_context(args=[])  # Empty args

    await open_ticket(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should mention /ticket in the usage hint
    assert "/ticket" in message
    # Should contain the warning emoji and instructions
    assert "⚠️" in message
    assert "Por favor escribe tu consulta" in message


@pytest.mark.asyncio
async def test_open_ticket_T2_with_args_calls_create_ticket(initialized_db):
    """T2: with args → calls create_ticket with correct (user_id, message)"""
    from database import create_ticket

    # Mock create_ticket to track calls and return a known ID
    original_create_ticket = create_ticket
    create_ticket = MagicMock(return_value=42)

    # Temporarily replace the function
    import handlers.tickets
    handlers.tickets.create_ticket = create_ticket

    try:
        update = make_update(user_id=999, username="testuser", first_name="Test")
        context = make_context(args=["Hola", "mundo"])  # Multiple args

        await open_ticket(update, context)

        # Should call create_ticket once with correct arguments
        create_ticket.assert_called_once()
        args, kwargs = create_ticket.call_args
        assert args[0] == 999  # user_id
        assert args[1] == "Hola mundo"  # space-joined message
    finally:
        # Restore original function
        handlers.tickets.create_ticket = original_create_ticket


@pytest.mark.asyncio
async def test_open_ticket_T3_with_args_reply_contains_ticket_id(initialized_db):
    """T3: with args → reply contains the ticket ID returned by create_ticket"""
    update = make_update(user_id=123)
    context = make_context(args=["Ticket de prueba"])

    await open_ticket(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should contain the ticket ID (which will be 1 since DB is fresh)
    assert "#1" in message  # Ticket ID should be 1 for first ticket


@pytest.mark.asyncio
async def test_open_ticket_T4_with_args_reply_contains_escaped_message(initialized_db):
    """T4: with args → reply contains the message (escaped, since B05)"""
    update = make_update(user_id=123)
    context = make_context(args=["Mensaje de prueba"])

    await open_ticket(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should contain the message (escaped)
    assert "Mensaje de prueba" in message


@pytest.mark.asyncio
async def test_open_ticket_T5_with_args_reply_parse_mode_markdown_v2(initialized_db):
    """T5: with args → reply called with parse_mode="MarkdownV2" (NOT "Markdown")"""
    update = make_update(user_id=123)
    context = make_context(args=["Prueba"])

    await open_ticket(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Check that parse_mode="MarkdownV2" was passed as keyword argument
    call_args = update.message.reply_text.call_args
    assert call_args[1]["parse_mode"] == "MarkdownV2"


@pytest.mark.asyncio
async def test_open_ticket_T6_markdown_chars_are_escaped(initialized_db):
    """T6: message with markdown chars → escape_markdown is applied"""
    update = make_update(user_id=123)
    context = make_context(args=["*bold* _italic_ `code` [link](url)"])

    await open_ticket(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should contain the escaped version (note: both underscores get escaped in MarkdownV2)
    assert r"\*bold\* \_italic\_ \`code\` \[link\]\(url\)" in message
    # Should NOT contain the raw unescaped version (this would indicate escaping failed)
    assert "*bold* _italic_ `code` [link](url)" not in message


@pytest.mark.asyncio
async def test_open_ticket_T7_multiple_args_space_joined(initialized_db):
    """T7: with multiple args → message is space-joined"""
    from database import create_ticket

    # Mock create_ticket to capture the message argument
    original_create_ticket = create_ticket
    captured_message = []

    def capture_message(user_id, message):
        captured_message.append(message)
        return 123  # return a fixed ID

    create_ticket = MagicMock(side_effect=capture_message)

    # Temporarily replace the function
    import handlers.tickets
    handlers.tickets.create_ticket = create_ticket

    try:
        update = make_update(user_id=456)
        context = make_context(args=["Hola", "mundo", "cruel", "mundo"])

        await open_ticket(update, context)

        # Should call create_ticket once with space-joined message
        assert len(captured_message) == 1
        assert captured_message[0] == "Hola mundo cruel mundo"
    finally:
        # Restore original function
        handlers.tickets.create_ticket = original_create_ticket


@pytest.mark.asyncio
async def test_check_status_T8_no_tickets_replies_no_tickets(initialized_db):
    """T8: user with no tickets → replies with 'No tienes tickets' (or similar)"""
    update = make_update(user_id=999)  # User with no tickets
    context = make_context()

    await check_status(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should indicate no tickets
    assert "No tienes tickets" in message
    assert "/ticket" in message  # Should suggest using /ticket


@pytest.mark.asyncio
async def test_check_status_T9_user_with_ticket_reply_contains_ticket_id(initialized_db):
    """T9: user with ticket → reply contains the ticket ID"""
    from database import upsert_user, create_ticket

    # Setup: create a user and a ticket
    upsert_user(telegram_id=123, username="test", first_name="Test")
    ticket_id = create_ticket(user_id=123, message="Mensaje de prueba")

    update = make_update(user_id=123)
    context = make_context()

    await check_status(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should contain the ticket ID
    assert f"#{ticket_id}" in message or str(ticket_id) in message


@pytest.mark.asyncio
async def test_check_status_T10_user_with_ticket_reply_contains_escaped_message(initialized_db):
    """T10: user with ticket → reply contains the message (escaped)"""
    from database import upsert_user, create_ticket

    # Setup: create a user and a ticket with special characters
    upsert_user(telegram_id=123, username="test", first_name="Test")
    ticket_id = create_ticket(user_id=123, message="*bold* y _italico_")

    update = make_update(user_id=123)
    context = make_context()

    await check_status(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should contain the escaped message
    assert r"\*bold\* y \_italico\_" in message


@pytest.mark.asyncio
async def test_check_status_T11_user_with_ticket_reply_parse_mode_markdown_v2(initialized_db):
    """T11: user with ticket → reply called with parse_mode="MarkdownV2" """
    from database import upsert_user, create_ticket

    # Setup: create a user and a ticket
    upsert_user(telegram_id=123, username="test", first_name="Test")
    create_ticket(user_id=123, message="Prueba")

    update = make_update(user_id=123)
    context = make_context()

    await check_status(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Check that parse_mode="MarkdownV2" was passed as keyword argument
    call_args = update.message.reply_text.call_args
    assert call_args[1]["parse_mode"] == "MarkdownV2"


@pytest.mark.asyncio
async def test_check_status_T12_user_with_ticket_reply_contains_status_capitalized(initialized_db):
    """T12: user with ticket → reply contains status (capitalized: 'Abierto' or 'Cerrado')"""
    from database import upsert_user, create_ticket, close_ticket

    # Test with abierto ticket
    upsert_user(telegram_id=123, username="test", first_name="Test")
    ticket_id = create_ticket(user_id=123, message="Ticket abierto")

    update = make_update(user_id=123)
    context = make_context()

    await check_status(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should contain capitalized status
    assert "Abierto" in message  # Status should be capitalized

    # Now test with cerrado ticket
    close_ticket(ticket_id)

    update2 = make_update(user_id=123)
    context2 = make_context()

    await check_status(update2, context2)

    # Should reply exactly once
    assert update2.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args2 = update2.message.reply_text.call_args
    message2 = call_args2[0][0]  # first positional argument

    # Should contain capitalized status
    assert "Cerrado" in message2  # Status should be capitalized


@pytest.mark.asyncio
async def test_check_status_T13_ticket_status_abierto_reply_contains_yellow_circle(initialized_db):
    """T13: ticket status 'abierto' → reply contains 🟡 emoji"""
    from database import upsert_user, create_ticket

    # Setup: create a user and an abierto ticket
    upsert_user(telegram_id=123, username="test", first_name="Test")
    create_ticket(user_id=123, message="Ticket de prueba")

    update = make_update(user_id=123)
    context = make_context()

    await check_status(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should contain yellow circle emoji for abierto status
    assert "🟡" in message


@pytest.mark.asyncio
async def test_check_status_T14_ticket_status_cerrado_reply_contains_green_circle(initialized_db):
    """T14: ticket status 'cerrado' → reply contains 🟢 emoji"""
    from database import upsert_user, create_ticket, close_ticket

    # Setup: create a user and a ticket, then close it
    upsert_user(telegram_id=123, username="test", first_name="Test")
    ticket_id = create_ticket(user_id=123, message="Ticket de prueba")
    close_ticket(ticket_id)  # Change status to cerrado

    update = make_update(user_id=123)
    context = make_context()

    await check_status(update, context)

    # Should reply exactly once
    assert update.message.reply_text.await_count == 1

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument

    # Should contain green circle emoji for cerrado status
    assert "🟢" in message