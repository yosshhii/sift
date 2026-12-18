"""Configure the Telegram bot command menu."""

from aiogram import Bot
from aiogram.types import BotCommand, BotCommandScopeAllPrivateChats

from sift.bot import lexicon


async def set_bot_commands(bot: Bot) -> None:
    """Register bot commands for private chats."""
    commands = [
        BotCommand(command=name, description=description)
        for name, description in lexicon.COMMANDS.items()
    ]

    await bot.set_my_commands(
        commands=commands,
        scope=BotCommandScopeAllPrivateChats(),
    )
