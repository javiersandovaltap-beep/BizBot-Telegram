"""Tests for handlers/start.py"""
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

from handlers.start import start, help_cmd, contacto
from config import BUSINESS_NAME, BUSINESS_CONTACT


def make_update(user_id=123, username="alice", first_name="Alice"):
    """Create a mock Update object with effective_user and message.reply_text."""
    update = MagicMock(spec=Update)
    update.effective_user.id = user_id
    update.effective_user.username = username
    update.effective_user.first_name = first_name
    update.message.reply_text = AsyncMock()
    return update


def make_context():
    """Create a mock ContextTypes.DEFAULT_TYPE."""
    return MagicMock(spec=ContextTypes.DEFAULT_TYPE)


@pytest.mark.asyncio
async def test_start_T1_calls_upsert_user_with_correct_args(initialized_db):
    """T1: calls upsert_user with correct (telegram_id, username, first_name)"""
    from database import upsert_user

    # Mock upsert_user to track calls
    original_upsert_user = upsert_user
    upsert_user = AsyncMock()

    # Temporarily replace the function
    import handlers.start
    handlers.start.upsert_user = upsert_user

    try:
        update = make_update(user_id=456, username="testuser", first_name="Test")
        context = make_context()

        await start(update, context)

        upsert_user.assert_called_once_with(456, "testuser", "Test")
    finally:
        # Restore original function
        handlers.start.upsert_user = original_upsert_user


@pytest.mark.asyncio
async def test_start_T2_reply_text_called_once(initialized_db):
    """T2: calls reply_text exactly once"""
    update = make_update()
    context = make_context()

    await start(update, context)

    assert update.message.reply_text.await_count == 1


@pytest.mark.asyncio
async def test_start_T3_reply_contains_business_name(initialized_db):
    """T3: reply_text message contains BUSINESS_NAME"""
    update = make_update()
    context = make_context()

    await start(update, context)

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument
    assert BUSINESS_NAME in message


@pytest.mark.asyncio
async def test_start_T4_reply_parse_mode_markdown(initialized_db):
    """T4: reply_text called with parse_mode="Markdown" """
    update = make_update()
    context = make_context()

    await start(update, context)

    # Check that parse_mode="Markdown" was passed as keyword argument
    call_args = update.message.reply_text.call_args
    assert call_args[1]["parse_mode"] == "Markdown"


@pytest.mark.asyncio
async def test_start_T5_handles_none_username(initialized_db):
    """T5: handles user with None username (uses "" as fallback)"""
    from database import upsert_user

    # Mock upsert_user to track calls
    original_upsert_user = upsert_user
    upsert_user = AsyncMock()

    import handlers.start
    handlers.start.upsert_user = upsert_user

    try:
        update = make_update(user_id=999, username=None, first_name="Test")
        context = make_context()

        await start(update, context)

        upsert_user.assert_called_once_with(999, "", "Test")
    finally:
        handlers.start.upsert_user = original_upsert_user


@pytest.mark.asyncio
async def test_start_T6_handles_none_first_name(initialized_db):
    """T6: handles user with None first_name (uses "" as fallback)"""
    from database import upsert_user

    # Mock upsert_user to track calls
    original_upsert_user = upsert_user
    upsert_user = AsyncMock()

    import handlers.start
    handlers.start.upsert_user = upsert_user

    try:
        update = make_update(user_id=888, username="testuser", first_name=None)
        context = make_context()

        await start(update, context)

        upsert_user.assert_called_once_with(888, "testuser", "")
    finally:
        handlers.start.upsert_user = original_upsert_user


@pytest.mark.asyncio
async def test_help_cmd_T7_reply_text_called_once(initialized_db):
    """T7: calls reply_text exactly once"""
    update = make_update()
    context = make_context()

    await help_cmd(update, context)

    assert update.message.reply_text.await_count == 1


@pytest.mark.asyncio
async def test_help_cmd_T8_reply_contains_commands(initialized_db):
    """T8: reply_text message contains "/start" and "/faq" and "/ticket" """
    update = make_update()
    context = make_context()

    await help_cmd(update, context)

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument
    assert "/start" in message
    assert "/faq" in message
    assert "/ticket" in message


@pytest.mark.asyncio
async def test_help_cmd_T9_reply_parse_mode_markdown(initialized_db):
    """T9: reply_text called with parse_mode="Markdown" """
    update = make_update()
    context = make_context()

    await help_cmd(update, context)

    # Check that parse_mode="Markdown" was passed as keyword argument
    call_args = update.message.reply_text.call_args
    assert call_args[1]["parse_mode"] == "Markdown"


@pytest.mark.asyncio
async def test_contacto_T10_reply_text_called_once(initialized_db):
    """T10: calls reply_text exactly once"""
    update = make_update()
    context = make_context()

    await contacto(update, context)

    assert update.message.reply_text.await_count == 1


@pytest.mark.asyncio
async def test_contacto_T11_reply_contains_business_name(initialized_db):
    """T11: reply_text message contains BUSINESS_NAME"""
    update = make_update()
    context = make_context()

    await contacto(update, context)

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument
    assert BUSINESS_NAME in message


@pytest.mark.asyncio
async def test_contacto_T12_reply_contains_business_contact(initialized_db):
    """T12: reply_text message contains BUSINESS_CONTACT"""
    update = make_update()
    context = make_context()

    await contacto(update, context)

    # Get the message argument passed to reply_text
    call_args = update.message.reply_text.call_args
    message = call_args[0][0]  # first positional argument
    assert BUSINESS_CONTACT in message


@pytest.mark.asyncio
async def test_contacto_T13_reply_parse_mode_markdown(initialized_db):
    """T13: reply_text called with parse_mode="Markdown" """
    update = make_update()
    context = make_context()

    await contacto(update, context)

    # Check that parse_mode="Markdown" was passed as keyword argument
    call_args = update.message.reply_text.call_args
    assert call_args[1]["parse_mode"] == "Markdown"