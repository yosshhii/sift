"""Configure the Telegram bot command menu."""

from aiogram import Bot
from aiogram.types import BotCommand, BotCommandScopeAllPrivateChats


async def set_bot_commands(bot: Bot) -> None:
    """Register bot commands for private chats."""
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="history", description="Мои документы"),
        BotCommand(command="help", description="Помощь"),
    ]

    await bot.set_my_commands(
        commands=commands,
        scope=BotCommandScopeAllPrivateChats(),
    )
