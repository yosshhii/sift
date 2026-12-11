"""Handle documents uploaded to the sift bot."""

import asyncio
from io import BytesIO
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.types import Message
from groq import APIError, AsyncGroq
from pypdf.errors import FileNotDecryptedError, PdfReadError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.core import TEXT_EXTRACTORS, summarize
from sift.database import create_document, get_or_create_user

document_router = Router()


@document_router.message(F.document)
async def process_document_message(
    message: Message,
    bot: Bot,
    llm_client: AsyncGroq,
    llm_model: str,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Read a file sent to the bot and generate a summary."""
    document = message.document
    if not document:
        return

    file_name = document.file_name or ""
    file_extension = Path(file_name).suffix.lower()
    extractor = TEXT_EXTRACTORS.get(file_extension)

    if extractor is None:
        await message.answer("Отправь документ в формате TXT или PDF.")
        return

    with BytesIO() as buffer:
        await bot.download(document.file_id, destination=buffer)
        content = buffer.getvalue()

    try:
        text = await asyncio.to_thread(extractor, content)
    except UnicodeDecodeError:
        await message.answer(
            "Сохрани TXT-файл в кодировке UTF-8 и отправь его ещё раз."
        )
        return
    except FileNotDecryptedError:
        await message.answer("Документ защищён паролем. Отправь PDF без пароля.")
        return
    except PdfReadError:
        await message.answer(
            "Не удалось прочитать PDF. Проверь, что файл открывается и не пуст."
        )
        return

    if not text.strip():
        if file_extension == ".pdf":
            await message.answer(
                "Не удалось извлечь текст из PDF. Я пока не распознаю сканы. "
                "Отправь PDF, в котором можно выделить текст, или TXT-файл."
            )
            return
        if file_extension == ".txt":
            await message.answer("Документ пустой. Отправь файл с текстом.")
            return

    answer_message = await message.answer("⏳ Составляю конспект…")

    try:
        summarized_text = await summarize(text, client=llm_client, model=llm_model)
        await answer_message.edit_text(summarized_text)
    except ValueError:
        await answer_message.edit_text(
            "В документе больше 30 000 символов. Раздели его на части и отправь их по очереди."
        )
        return
    except (RuntimeError, APIError):
        await answer_message.edit_text(
            "Не удалось составить конспект. Попробуй ещё раз позже."
        )
        return

    try:
        if message.from_user is None:
            return

        async with session_factory.begin() as session:
            user = await get_or_create_user(
                session,
                telegram_id=message.from_user.id,
            )

            await create_document(
                session,
                user_id=user.id,
                file_name=file_name,
                content=text,
                summary=summarized_text,
            )
    except SQLAlchemyError:
        await message.answer(
            "⚠️ Не удалось сохранить документ в истории. Попробуй загрузить его позже."
        )
