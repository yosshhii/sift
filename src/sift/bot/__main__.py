"""Bot entry point."""

import asyncio

from aiogram import Bot, Dispatcher
from groq import AsyncGroq

from sift.bot.handlers import command_router, document_router
from sift.config import Config, load_config


async def main():
    """Connect routers and start polling."""
    config: Config = load_config()

    bot = Bot(token=config.bot.token)
    dp = Dispatcher()

    dp.include_routers(command_router, document_router)

    async with AsyncGroq(api_key=config.llm.token) as client:
        await dp.start_polling(bot, llm_client=client, llm_model=config.llm.model)


if __name__ == "__main__":
    asyncio.run(main())
