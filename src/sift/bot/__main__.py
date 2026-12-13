"""Bot entry point."""

import asyncio
import sys

from aiogram import Bot, Dispatcher
from groq import AsyncGroq

from sift.bot.handlers import command_router, document_router, history_router
from sift.config import Config, load_config
from sift.database import create_engine, create_session_factory


async def main():
    """Connect routers and start polling."""
    config: Config = load_config()

    bot = Bot(token=config.bot.token)
    dp = Dispatcher()

    engine = create_engine(config.db)
    session_factory = create_session_factory(engine)

    dp.include_routers(
        command_router,
        document_router,
        history_router,
    )

    try:
        async with AsyncGroq(api_key=config.llm.token) as client:
            await dp.start_polling(
                bot,
                llm_client=client,
                llm_model=config.llm.model,
                session_factory=session_factory,
            )
    finally:
        await engine.dispose()


if __name__ == "__main__":
    if sys.platform == "win32":
        # Psycopg's async connections don't support the default Windows ProactorEventLoop.
        asyncio.run(main(), loop_factory=asyncio.SelectorEventLoop)
    else:
        asyncio.run(main())
