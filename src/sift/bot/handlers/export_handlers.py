"""Handle Markdown and Obsidian export callbacks."""

import asyncio
import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.bot.callbacks import MarkdownExportCallback, ObsidianExportCallback
from sift.config import Obsidian
from sift.core.export import generate_markdown, markdown_filename
from sift.core.obsidian import save_to_obsidian
from sift.database import Document, get_document

logger = logging.getLogger(__name__)
export_router = Router()


async def _prepare_export(
    callback: CallbackQuery,
    document_id: int,
    session_factory: async_sessionmaker[AsyncSession],
) -> tuple[Document, str] | None:
    """Load the sender's document and render its saved summary."""
    try:
        async with session_factory() as session:
            document = await get_document(
                session,
                document_id=document_id,
                telegram_id=callback.from_user.id,
            )
    except SQLAlchemyError as exc:
        logger.error("Failed to retrieve document for export (%s).", type(exc).__name__)
        await callback.answer("Не удалось получить документ.", show_alert=True)
        return None

    if document is None:
        await callback.answer("Документ не найден.", show_alert=True)
        return None

    try:
        markdown = generate_markdown(
            file_name=document.file_name,
            summary=document.summary,
            created_at=document.created_at,
            document_id=document.id,
        )
    except (ValueError, OSError) as exc:
        logger.error("Failed to generate Markdown (%s).", type(exc).__name__)
        await callback.answer("Не удалось подготовить файл.", show_alert=True)
        return None
    return document, markdown


@export_router.callback_query(MarkdownExportCallback.filter(F.document_id > 0))
async def process_markdown_export(
    callback: CallbackQuery,
    callback_data: MarkdownExportCallback,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Send the stored summary as a Markdown file."""
    if not isinstance(callback.message, Message):
        await callback.answer("Сообщение недоступно.", show_alert=True)
        return

    result = await _prepare_export(callback, callback_data.document_id, session_factory)
    if result is None:
        return

    document, markdown = result
    file = BufferedInputFile(
        markdown.encode("utf-8"), filename=markdown_filename(document.file_name)
    )
    try:
        await callback.message.answer_document(file, caption="📄 Конспект в Markdown")
    except TelegramAPIError as exc:
        logger.error("Failed to send Markdown file (%s).", type(exc).__name__)
        await callback.answer("Не удалось отправить файл.", show_alert=True)
        return
    await callback.answer()


@export_router.callback_query(ObsidianExportCallback.filter(F.document_id > 0))
async def process_obsidian_export(
    callback: CallbackQuery,
    callback_data: ObsidianExportCallback,
    session_factory: async_sessionmaker[AsyncSession],
    obsidian: Obsidian,
) -> None:
    """Save the stored summary as a note in the local Obsidian vault."""
    if not obsidian.enabled or obsidian.vault_path is None:
        await callback.answer("Интеграция с Obsidian отключена.", show_alert=True)
        return
    if not obsidian.can_export(telegram_id=callback.from_user.id):
        await callback.answer("Сохранение в Obsidian недоступно.", show_alert=True)
        return

    result = await _prepare_export(callback, callback_data.document_id, session_factory)
    if result is None:
        return

    document, markdown = result
    try:
        path = await asyncio.to_thread(
            save_to_obsidian,
            markdown,
            file_name=document.file_name,
            document_id=document.id,
            vault_path=obsidian.vault_path,
        )
    except FileExistsError:
        await callback.answer(
            "Такая заметка уже есть в Obsidian. Файл остался без изменений.",
            show_alert=True,
        )
        return
    except (OSError, ValueError) as exc:
        logger.error("Failed to save Obsidian note (%s).", type(exc).__name__)
        await callback.answer(
            "Не удалось сохранить заметку в Obsidian.", show_alert=True
        )
        return

    await callback.answer()
    if isinstance(callback.message, Message):
        await callback.message.answer(f"✅ Заметка сохранена в Obsidian: {path.name}")
