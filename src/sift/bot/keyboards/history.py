"""Build inline keyboards for document history navigation."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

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
            callback_data=f"document:{document.id}:{page}",
        )

    builder.adjust(1)

    navigation: list[InlineKeyboardButton] = []

    if page > 1:
        navigation.append(
            InlineKeyboardButton(
                text="Назад",
                callback_data=f"history:{page - 1}",
            )
        )

    if has_next:
        navigation.append(
            InlineKeyboardButton(
                text="Вперёд",
                callback_data=f"history:{page + 1}",
            )
        )

    if navigation:
        builder.row(*navigation)

    return builder.as_markup()
