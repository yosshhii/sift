"""Bot entry point."""

import asyncio

from aiogram import Bot, Dispatcher

from sift.bot.handlers import command_router, document_router

from .config import Config, load_config


async def main():
    """Connect routers and start polling."""
    config: Config = load_config()

    bot = Bot(token=config.bot.token)
    dp = Dispatcher()

    dp.include_routers(command_router, document_router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
