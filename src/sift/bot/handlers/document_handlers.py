"""Handle documents uploaded to the sift bot."""

import asyncio
import logging
from io import BytesIO
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import Message
from groq import APIError, AsyncGroq, RateLimitError
from pypdf.errors import FileNotDecryptedError, PdfReadError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.bot import lexicon
from sift.bot.keyboards import build_document_keyboard
from sift.config import Obsidian
from sift.core import TEXT_EXTRACTORS, summarize_document
from sift.core.config_summarization import MAX_DOCUMENT_CHARS
from sift.database import create_document, get_or_create_user

document_router = Router()

logger = logging.getLogger(__name__)


@document_router.message(F.document, F.chat.type == "private")
async def process_document_message(
    message: Message,
    bot: Bot,
    llm_client: AsyncGroq,
    llm_model: str,
    session_factory: async_sessionmaker[AsyncSession],
    obsidian: Obsidian,
) -> None:
    """Read a file sent to the bot and generate a summary."""
    document = message.document
    if not document:
        return

    file_name = document.file_name or ""
    file_extension = Path(file_name).suffix.lower()
    extractor = TEXT_EXTRACTORS.get(file_extension)

    if extractor is None:
        await message.answer(lexicon.UNSUPPORTED_FILE)
        return

    try:
        with BytesIO() as buffer:
            await bot.download(document.file_id, destination=buffer)
            content = buffer.getvalue()
    except (TelegramAPIError, OSError) as exc:
        logger.error("Failed to download document (%s).", type(exc).__name__)
        await message.answer(lexicon.DOWNLOAD_FAILED)
        return

    try:
        text = await asyncio.to_thread(extractor, content)
    except UnicodeDecodeError:
        await message.answer(lexicon.INVALID_ENCODING)
        return
    except FileNotDecryptedError:
        await message.answer(lexicon.LOCKED_PDF)
        return
    except PdfReadError:
        await message.answer(lexicon.INVALID_PDF)
        return

    if not text.strip():
        await message.answer(
            lexicon.EMPTY_PDF if file_extension == ".pdf" else lexicon.EMPTY_FILE
        )
        return

    if len(text) > MAX_DOCUMENT_CHARS:
        await message.answer(lexicon.document_too_long(len(text)))
        return

    answer_message = await message.answer(lexicon.processing(file_name))

    try:
        logger.info("Summarizing document (%d characters).", len(text))
        summarized_text = await summarize_document(
            text, client=llm_client, model=llm_model
        )
        await answer_message.edit_text(lexicon.summary(file_name, summarized_text))
    except ValueError:
        logger.exception("Invalid input for document summarization.")
        await answer_message.edit_text(lexicon.INVALID_TEXT)
        return
    except RateLimitError:
        logger.warning("Groq rate limit exceeded.")
        await answer_message.edit_text(lexicon.RATE_LIMIT)
        return
    except RuntimeError as exc:
        logger.error("Failed to generate document summary: %s", exc)
        await answer_message.edit_text(lexicon.SUMMARY_FAILED)
        return
    except APIError as exc:
        logger.error("Failed to generate document summary (%s).", type(exc).__name__)
        await answer_message.edit_text(lexicon.SUMMARY_FAILED)
        return

    try:
        if message.from_user is None:
            return

        async with session_factory.begin() as session:
            user = await get_or_create_user(
                session,
                telegram_id=message.from_user.id,
            )

            saved_document = await create_document(
                session,
                user_id=user.id,
                file_name=file_name,
                content=text,
                summary=summarized_text,
            )

        logger.info("Saved document and summary to history.")

        keyboard = build_document_keyboard(
            document_id=saved_document.id,
            page=1,
            show_obsidian=obsidian.can_export(telegram_id=message.from_user.id),
        )

        await answer_message.edit_reply_markup(
            reply_markup=keyboard,
        )

    except SQLAlchemyError as exc:
        logger.error(
            "Failed to save document and summary to history (%s).", type(exc).__name__
        )
        await message.answer(lexicon.SAVE_FAILED)
