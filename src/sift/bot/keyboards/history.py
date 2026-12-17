"""Build inline keyboards for document history navigation."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from sift.bot.callbacks import (
    ConfirmDeleteCallback,
    DeleteCallback,
    DocumentCallback,
    HistoryCallback,
    MarkdownExportCallback,
    ObsidianExportCallback,
)
from sift.database import Document


def build_history_keyboard(
    documents: list[Document],
    *,
    page: int,
    has_next: bool,
) -> InlineKeyboardMarkup:
    """Build a paginated keyboard with the user's documents."""
    builder = InlineKeyboardBuilder()

    for document in documents:
        builder.button(
            text=document.file_name,
            callback_data=DocumentCallback(
                document_id=document.id,
                page=page,
            ).pack(),
        )

    builder.adjust(1)

    navigation: list[InlineKeyboardButton] = []

    if page > 1:
        navigation.append(
            InlineKeyboardButton(
                text="Назад",
                callback_data=HistoryCallback(page=page - 1).pack(),
            )
        )

    if has_next:
        navigation.append(
            InlineKeyboardButton(
                text="Вперёд",
                callback_data=HistoryCallback(page=page + 1).pack(),
            )
        )

    if navigation:
        builder.row(*navigation)

    return builder.as_markup()


def build_document_keyboard(
    *,
    document_id: int,
    page: int,
    show_obsidian: bool = False,
) -> InlineKeyboardMarkup:
    """Build a keyboard for document export, deletion, and history navigation."""
    builder = InlineKeyboardBuilder()

    builder.button(
        text="Скачать Markdown",
        callback_data=MarkdownExportCallback(document_id=document_id).pack(),
    )
    if show_obsidian:
        builder.button(
            text="Сохранить в Obsidian",
            callback_data=ObsidianExportCallback(document_id=document_id).pack(),
        )
    builder.button(
        text="Удалить",
        callback_data=DeleteCallback(document_id=document_id, page=page).pack(),
    )
    builder.button(
        text="К истории",
        callback_data=HistoryCallback(page=page).pack(),
    )

    builder.adjust(1)

    return builder.as_markup()


def build_delete_confirmation_keyboard(
    *,
    document_id: int,
    page: int,
) -> InlineKeyboardMarkup:
    """Build a keyboard for confirming or cancelling document deletion."""
    builder = InlineKeyboardBuilder()

    builder.button(
        text="Удалить",
        callback_data=ConfirmDeleteCallback(document_id=document_id, page=page).pack(),
    )

    builder.button(
        text="Отмена",
        callback_data=DocumentCallback(document_id=document_id, page=page).pack(),
    )

    return builder.as_markup()
