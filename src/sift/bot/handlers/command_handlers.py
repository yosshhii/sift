"""Handle user commands."""

import logging

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.core.config_summarization import MAX_DOCUMENT_CHARS
from sift.database import get_or_create_user

command_router = Router()

logger = logging.getLogger(__name__)


@command_router.message(CommandStart())
async def process_start_command(
    message: Message, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    """Handle /start command."""
    limit = f"{MAX_DOCUMENT_CHARS:,}".replace(",", " ")
    await message.answer(
        "👋 Привет! Я Sift. Отправь мне документ, и я составлю краткий конспект.\n\n"
        "📄 Подойдут TXT и Markdown (.md) в кодировке UTF-8 "
        "или PDF с текстом, который можно выделить.\n\n"
        f"В одном документе может быть до {limit} символов. "
        "Длинные тексты я разбиваю на части и собираю в один конспект.\n\n"
        "Less noise. More knowledge."
    )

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
    await message.answer("Помощь")
