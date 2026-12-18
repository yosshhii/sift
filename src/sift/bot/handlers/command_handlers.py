"""Handle user commands."""

import logging

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.bot import lexicon
from sift.bot.callbacks import HelpCallback, MenuCallback
from sift.bot.keyboards import build_welcome_keyboard
from sift.database import get_or_create_user

command_router = Router()

logger = logging.getLogger(__name__)


@command_router.message(CommandStart())
async def process_start_command(
    message: Message, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    """Handle /start command."""
    keyboard = build_welcome_keyboard() if message.chat.type == "private" else None
    await message.answer(lexicon.START, reply_markup=keyboard)

    try:
        if message.from_user is None:
            return

        async with session_factory.begin() as session:
            await get_or_create_user(
                session,
                telegram_id=message.from_user.id,
            )
    except SQLAlchemyError:
        logger.exception("Failed to register Telegram user.")


@command_router.message(Command("help"))
async def process_help_command(message: Message) -> None:
    """Display bot capabilities and usage instructions."""
    keyboard = (
        build_welcome_keyboard(show_help=False)
        if message.chat.type == "private"
        else None
    )
    await message.answer(lexicon.HELP, reply_markup=keyboard)


@command_router.callback_query(MenuCallback.filter())
async def process_menu_callback(callback: CallbackQuery) -> None:
    """Restore the start screen without registering the user again."""
    if not isinstance(callback.message, Message):
        await callback.answer(lexicon.MESSAGE_UNAVAILABLE, show_alert=True)
        return
    await callback.answer()
    await callback.message.edit_text(
        lexicon.START, reply_markup=build_welcome_keyboard()
    )


@command_router.callback_query(HelpCallback.filter())
async def process_help_callback(callback: CallbackQuery) -> None:
    """Show the same instructions as /help without sending a second message."""
    if not isinstance(callback.message, Message):
        await callback.answer(lexicon.MESSAGE_UNAVAILABLE, show_alert=True)
        return
    await callback.answer()
    await callback.message.edit_text(
        lexicon.HELP, reply_markup=build_welcome_keyboard(show_help=False)
    )
