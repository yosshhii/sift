"""Handle user commands."""

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

command_router = Router()


@command_router.message(CommandStart())
async def process_start_command(message: Message) -> None:
    """Handle /start command."""
    await message.answer("Привет! \nОтправь txt файл.")
