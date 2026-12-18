"""Handle unsupported Telegram messages."""

from aiogram import Router, F
from aiogram.types import Message

other_router = Router()


@other_router.message(F.chat.type == "private")
async def process_other_message(message: Message) -> None:
    """Respond to unsupported messages."""
    await message.answer("Неподдерживамое сообщение")
