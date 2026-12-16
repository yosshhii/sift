"""Handle Markdown and Obsidian export callbacks."""

import asyncio
from pathlib import Path

from aiogram import F, Router
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.config import Obsidian
from sift.core.export import generate_markdown
from sift.core.obsidian import save_to_obsidian
from sift.database import Document
from sift.database.repository import get_document

export_router = Router()

MD_PREFIX = "export_md:"
OBSIDIAN_PREFIX = "export_obsidian:"


def _document_id(data: str | None, prefix: str) -> int | None:
    """Parse a document ID from callback data."""
    if not data or not data.startswith(prefix):
        return None
    try:
        return int(data.removeprefix(prefix))
    except ValueError:
        return None


async def _get_user_document(
    callback: CallbackQuery,
    document_id: int,
    session_factory: async_sessionmaker[AsyncSession],
) -> Document | None:
    """Fetch a document owned by the callback sender."""
    if callback.from_user is None:
        return None
    async with session_factory() as session:
        return await get_document(
            session,
            document_id=document_id,
            telegram_id=callback.from_user.id,
        )


@export_router.callback_query(F.data.startswith(MD_PREFIX))
async def process_markdown_export(
    callback: CallbackQuery,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Send the stored summary as a Markdown file."""
    document_id = _document_id(callback.data, MD_PREFIX)
    if document_id is None:
        await callback.answer("Некорректный запрос.", show_alert=True)
        return

    try:
        document = await _get_user_document(callback, document_id, session_factory)
    except SQLAlchemyError:
        await callback.answer("Не удалось получить документ.", show_alert=True)
        return

    if document is None:
        await callback.answer("Документ не найден.", show_alert=True)
        return

    try:
        markdown = generate_markdown(
            file_name=document.file_name,
            summary=document.summary,
            created_at=document.created_at,
            document_id=document.id,
        )
    except (ValueError, OSError):
        await callback.answer("Не удалось подготовить файл.", show_alert=True)
        return

    file_name = f"{Path(document.file_name).stem or 'sift'}.md"
    file = BufferedInputFile(markdown.encode("utf-8"), filename=file_name)
    if isinstance(callback.message, Message):
        await callback.message.answer_document(file, caption="📄 Конспект в Markdown")
    await callback.answer()


@export_router.callback_query(F.data.startswith(OBSIDIAN_PREFIX))
async def process_obsidian_export(
    callback: CallbackQuery,
    session_factory: async_sessionmaker[AsyncSession],
    obsidian: Obsidian,
) -> None:
    """Save the stored summary as a note in the local Obsidian vault."""
    if not obsidian.enabled or obsidian.vault_path is None:
        await callback.answer("Интеграция с Obsidian отключена.", show_alert=True)
        return
    if callback.from_user is None or obsidian.owner_id != callback.from_user.id:
        await callback.answer("Сохранение в Obsidian недоступно.", show_alert=True)
        return

    document_id = _document_id(callback.data, OBSIDIAN_PREFIX)
    if document_id is None:
        await callback.answer("Некорректный запрос.", show_alert=True)
        return

    try:
        document = await _get_user_document(callback, document_id, session_factory)
    except SQLAlchemyError:
        await callback.answer("Не удалось получить документ.", show_alert=True)
        return

    if document is None:
        await callback.answer("Документ не найден.", show_alert=True)
        return

    markdown = generate_markdown(
        file_name=document.file_name,
        summary=document.summary,
        created_at=document.created_at,
        document_id=document.id,
    )

    try:
        path = await asyncio.to_thread(
            save_to_obsidian,
            markdown,
            file_name=document.file_name,
            vault_path=obsidian.vault_path,
        )
    except (OSError, ValueError):
        await callback.answer(
            "Не удалось сохранить заметку в Obsidian.", show_alert=True
        )
        return

    await callback.answer()
    if isinstance(callback.message, Message):
        await callback.message.answer(f"✅ Заметка сохранена в Obsidian: {path.name}")
