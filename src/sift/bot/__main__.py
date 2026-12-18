"""Bot entry point."""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from groq import AsyncGroq

from sift.bot.commands import set_bot_commands
from sift.bot.handlers import (
    command_router,
    document_router,
    export_router,
    history_router,
    other_router,
)
from sift.config import Config, load_config
from sift.database import create_engine, create_session_factory


async def main():
    """Connect routers and start polling."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger = logging.getLogger(__name__)

    config: Config = load_config()

    bot = Bot(
        token=config.bot.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()

    engine = create_engine(config.db)
    session_factory = create_session_factory(engine)

    dp.include_routers(
        command_router,
        document_router,
        history_router,
        export_router,
        other_router,
    )

    try:
        async with AsyncGroq(api_key=config.llm.token) as client:
            logger.info("Starting Telegram polling.")
            await set_bot_commands(bot)
            await dp.start_polling(
                bot,
                llm_client=client,
                llm_model=config.llm.model,
                session_factory=session_factory,
                obsidian=config.obsidian,
            )
    finally:
        logger.info("Shutting down the bot.")
        await engine.dispose()


if __name__ == "__main__":
    if sys.platform == "win32":
        # Psycopg's async connections don't support the default Windows ProactorEventLoop.
        asyncio.run(main(), loop_factory=asyncio.SelectorEventLoop)
    else:
        asyncio.run(main())
