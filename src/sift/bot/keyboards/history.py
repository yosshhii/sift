"""Build inline keyboards for document history navigation."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from sift.bot import lexicon
from sift.bot.callbacks import (
    ConfirmDeleteCallback,
    DeleteCallback,
    DocumentCallback,
    HelpCallback,
    HistoryCallback,
    MarkdownExportCallback,
    MenuCallback,
    ObsidianExportCallback,
)
from sift.database import Document


def _menu_button() -> InlineKeyboardButton:
    """Return a shared navigation button for secondary screens."""
    return InlineKeyboardButton(
        text=lexicon.MAIN_MENU, callback_data=MenuCallback().pack()
    )


def build_welcome_keyboard(*, show_help: bool = True) -> InlineKeyboardMarkup:
    """Open recent documents or instructions directly from a private chat."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text=lexicon.MY_DOCUMENTS,
        callback_data=HistoryCallback(page=1).pack(),
        style="primary",
    )
    if show_help:
        builder.button(text=lexicon.HOW_TO, callback_data=HelpCallback().pack())
    else:
        builder.row(_menu_button())
    builder.adjust(1)
    return builder.as_markup()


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
            text=lexicon.document_button(document.file_name),
            callback_data=DocumentCallback(
                document_id=document.id,
                page=page,
            ).pack(),
        )

    builder.adjust(1)

    navigation: list[InlineKeyboardButton] = []

    if documents and page > 1:
        navigation.append(
            InlineKeyboardButton(
                text=lexicon.PREVIOUS,
                callback_data=HistoryCallback(page=page - 1).pack(),
            )
        )

    if has_next:
        navigation.append(
            InlineKeyboardButton(
                text=lexicon.NEXT,
                callback_data=HistoryCallback(page=page + 1).pack(),
            )
        )

    if navigation:
        builder.row(*navigation)

    builder.row(_menu_button())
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
        text=lexicon.DOWNLOAD,
        style="primary",
        callback_data=MarkdownExportCallback(document_id=document_id).pack(),
    )
    if show_obsidian:
        builder.button(
            text=lexicon.SAVE_OBSIDIAN,
            callback_data=ObsidianExportCallback(document_id=document_id).pack(),
        )
    builder.adjust(1)
    builder.row(
        InlineKeyboardButton(
            text=lexicon.MY_DOCUMENTS,
            callback_data=HistoryCallback(page=page).pack(),
        ),
        InlineKeyboardButton(
            text=lexicon.DELETE,
            callback_data=DeleteCallback(document_id=document_id, page=page).pack(),
        ),
    )
    builder.row(_menu_button())

    return builder.as_markup()


def build_delete_confirmation_keyboard(
    *,
    document_id: int,
    page: int,
) -> InlineKeyboardMarkup:
    """Build a keyboard for confirming or cancelling document deletion."""
    builder = InlineKeyboardBuilder()

    builder.button(
        text=lexicon.CONFIRM_DELETE,
        style="danger",
        callback_data=ConfirmDeleteCallback(document_id=document_id, page=page).pack(),
    )

    builder.button(
        text=lexicon.CANCEL,
        callback_data=DocumentCallback(document_id=document_id, page=page).pack(),
    )
    builder.row(_menu_button())

    return builder.as_markup()
