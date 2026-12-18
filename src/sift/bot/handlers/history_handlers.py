"""Handle document history and navigation callbacks."""

import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.bot import lexicon
from sift.bot.callbacks import (
    ConfirmDeleteCallback,
    DeleteCallback,
    DocumentCallback,
    HistoryCallback,
)
from sift.bot.keyboards import (
    build_delete_confirmation_keyboard,
    build_document_keyboard,
    build_history_keyboard,
)
from sift.config import Obsidian
from sift.database import delete_document, get_document, get_user_documents

history_router = Router()

logger = logging.getLogger(__name__)

PAGE_SIZE = 5
valid_document = (F.document_id > 0) & (F.page > 0)


async def get_history_page(
    session_factory: async_sessionmaker[AsyncSession],
    *,
    telegram_id: int,
    page: int,
) -> tuple[str, InlineKeyboardMarkup]:
    """Build a document history page with navigation buttons."""
    async with session_factory() as session:
        documents = await get_user_documents(
            session,
            telegram_id=telegram_id,
            limit=PAGE_SIZE + 1,
            offset=(page - 1) * PAGE_SIZE,
        )

        if not documents and page > 1:
            page -= 1
            documents = await get_user_documents(
                session,
                telegram_id=telegram_id,
                limit=PAGE_SIZE + 1,
                offset=(page - 1) * PAGE_SIZE,
            )

    has_next = len(documents) > PAGE_SIZE

    history_keyboard = build_history_keyboard(
        documents[:PAGE_SIZE],
        page=page,
        has_next=has_next,
    )

    text = lexicon.history(page) if documents else lexicon.EMPTY_HISTORY
    return text, history_keyboard


@history_router.message(Command("history"), F.chat.type == "private")
async def process_history_command(
    message: Message,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Display the first page of the user's document history."""
    try:
        if message.from_user is None:
            return

        text, keyboard = await get_history_page(
            session_factory, telegram_id=message.from_user.id, page=1
        )

        await message.answer(text, reply_markup=keyboard)

    except SQLAlchemyError as exc:
        logger.error("Failed to retrieve document history (%s).", type(exc).__name__)
        await message.answer(lexicon.HISTORY_FAILED)


@history_router.callback_query(HistoryCallback.filter(F.page > 0))
async def process_history_callback(
    callback: CallbackQuery,
    callback_data: HistoryCallback,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Display the requested page of the user's document history."""
    if not isinstance(callback.message, Message):
        await callback.answer(lexicon.MESSAGE_UNAVAILABLE)
        return

    try:
        text, keyboard = await get_history_page(
            session_factory,
            telegram_id=callback.from_user.id,
            page=callback_data.page,
        )

        await callback.message.edit_text(text, reply_markup=keyboard)
        await callback.answer()

    except SQLAlchemyError as exc:
        logger.error("Failed to load history page (%s).", type(exc).__name__)
        await callback.answer(
            lexicon.HISTORY_FAILED,
            show_alert=True,
        )


@history_router.callback_query(DocumentCallback.filter(valid_document))
async def process_document_callback(
    callback: CallbackQuery,
    callback_data: DocumentCallback,
    session_factory: async_sessionmaker[AsyncSession],
    obsidian: Obsidian,
) -> None:
    """Display a saved document's summary and available actions."""
    if not isinstance(callback.message, Message):
        await callback.answer(lexicon.MESSAGE_UNAVAILABLE)
        return

    try:
        async with session_factory() as session:
            document = await get_document(
                session,
                document_id=callback_data.document_id,
                telegram_id=callback.from_user.id,
            )

    except SQLAlchemyError as exc:
        logger.error("Failed to retrieve document (%s).", type(exc).__name__)
        await callback.answer(
            lexicon.DOCUMENT_FAILED,
            show_alert=True,
        )
        return

    if document is None:
        await callback.answer(
            lexicon.DOCUMENT_MISSING,
            show_alert=True,
        )
        return

    text = lexicon.summary(document.file_name, document.summary)

    keyboard = build_document_keyboard(
        document_id=callback_data.document_id,
        page=callback_data.page,
        show_obsidian=obsidian.can_export(telegram_id=callback.from_user.id),
    )

    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@history_router.callback_query(DeleteCallback.filter(valid_document))
async def process_delete_callback(
    callback: CallbackQuery,
    callback_data: DeleteCallback,
) -> None:
    """Ask the user to confirm document deletion."""
    if not isinstance(callback.message, Message):
        await callback.answer(lexicon.MESSAGE_UNAVAILABLE)
        return

    keyboard = build_delete_confirmation_keyboard(
        document_id=callback_data.document_id,
        page=callback_data.page,
    )

    text = lexicon.DELETE_PROMPT

    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@history_router.callback_query(ConfirmDeleteCallback.filter(valid_document))
async def process_confirm_delete_callback(
    callback: CallbackQuery,
    callback_data: ConfirmDeleteCallback,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Delete the selected document and refresh the user's history."""
    if not isinstance(callback.message, Message):
        await callback.answer(lexicon.MESSAGE_UNAVAILABLE)
        return

    try:
        async with session_factory() as session:
            is_deleted = await delete_document(
                session,
                document_id=callback_data.document_id,
                telegram_id=callback.from_user.id,
            )

            await session.commit()
    except SQLAlchemyError as exc:
        logger.error("Failed to delete document (%s).", type(exc).__name__)
        await callback.answer(
            lexicon.DELETE_FAILED,
            show_alert=True,
        )
        return

    if not is_deleted:
        await callback.answer(
            lexicon.DOCUMENT_MISSING,
            show_alert=True,
        )
        return

    try:
        text, keyboard = await get_history_page(
            session_factory,
            telegram_id=callback.from_user.id,
            page=callback_data.page,
        )

        await callback.message.edit_text(text, reply_markup=keyboard)
        await callback.answer(lexicon.DELETED)

    except SQLAlchemyError as exc:
        logger.error(
            "Failed to refresh history after document deletion (%s).",
            type(exc).__name__,
        )
        await callback.answer(
            lexicon.REFRESH_FAILED,
            show_alert=True,
        )
