"""Handle user commands."""

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

command_router = Router()


@command_router.message(CommandStart())
async def process_start_command(message: Message) -> None:
    """Handle /start command."""
    await message.answer(
        "👋 Привет! Я Sift — твой помощник в работе с информацией.\n\n"
        "📄 Отправь мне документ, и я составлю краткий конспект, "
        "выделив главные мысли и ключевые факты.\n\n"
        "Поддерживаемые форматы: TXT и PDF.\n"
        "Максимальный объём текста: 30 000 символов.\n\n"
        "Less noise. More knowledge."
    )
