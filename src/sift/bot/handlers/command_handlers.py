"""Handle user commands."""

import logging

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.database import get_or_create_user

command_router = Router()

logger = logging.getLogger(__name__)


@command_router.message(CommandStart())
async def process_start_command(
    message: Message, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    """Handle /start command."""
    await message.answer(
        "👋 Привет! Я Sift — твой помощник в работе с информацией.\n\n"
        "📄 Отправь мне документ, и я составлю краткий конспект, "
        "выделив главные мысли и ключевые факты.\n\n"
        "Поддерживаемые форматы: TXT и PDF.\n"
        "Максимальный объём текста: 30 000 символов.\n\n"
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
