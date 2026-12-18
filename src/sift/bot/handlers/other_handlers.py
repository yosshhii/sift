"""Handle unsupported Telegram messages."""

from aiogram import F, Router
from aiogram.types import Message

from sift.bot import lexicon

other_router = Router()


@other_router.message(F.chat.type == "private")
async def process_other_message(message: Message) -> None:
    """Respond to unsupported messages."""
    await message.answer(lexicon.UNSUPPORTED_MESSAGE)
