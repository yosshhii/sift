"""Handle document history and navigation callbacks."""

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from sift.bot.keyboards import build_document_keyboard, build_history_keyboard
from sift.database import get_document, get_user_documents

history_router = Router()

PAGE_SIZE = 5


async def get_history_page(
    session_factory: async_sessionmaker[AsyncSession],
    *,
    telegram_id: int,
    page: int,
) -> tuple[str, InlineKeyboardMarkup | None]:
    """Build a document history page with navigation buttons."""
    async with session_factory() as session:
        documents = await get_user_documents(
            session,
            telegram_id=telegram_id,
            limit=PAGE_SIZE + 1,
            offset=(page - 1) * PAGE_SIZE,
        )

    if not documents:
        return "📭 У тебя пока нет сохранённых документов.", None

    has_next = len(documents) > PAGE_SIZE

    history_keyboard = build_history_keyboard(
        documents[:PAGE_SIZE],
        page=page,
        has_next=has_next,
    )

    text = (
        "📚 Твои документы\n\n"
        "Выбери документ, чтобы открыть конспект.\n\n"
        f"Страница {page}"
    )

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

    except SQLAlchemyError:
        await message.answer("История временно недоступна. Попробуй ещё раз позже.")


@history_router.callback_query(F.data.startswith("history:"))
async def process_history_callback(
    callback: CallbackQuery,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Display the requested page of the user's document history."""
    if not callback.data or not isinstance(callback.message, Message):
        await callback.answer("Не удалось обработать запрос.")
        return

    page = int(callback.data.split(":")[1])

    try:
        text, keyboard = await get_history_page(
            session_factory,
            telegram_id=callback.from_user.id,
            page=page,
        )

        await callback.message.edit_text(text, reply_markup=keyboard)
        await callback.answer()

    except SQLAlchemyError:
        await callback.answer(
            "История временно недоступна. Попробуй ещё раз позже.",
            show_alert=True,
        )


@history_router.callback_query(F.data.startswith("document:"))
async def process_document_callback(
    callback: CallbackQuery,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Display a saved document's summary and available actions."""
    if not callback.data or not isinstance(callback.message, Message):
        await callback.answer("Не удалось обработать запрос.")
        return

    document_id = int(callback.data.split(":")[1])
    page = int(callback.data.split(":")[2])

    try:
        async with session_factory() as session:
            document = await get_document(
                session,
                document_id=document_id,
                telegram_id=callback.from_user.id,
            )

    except SQLAlchemyError:
        await callback.answer(
            "Не удалось получить документ. Попробуй ещё раз позже.",
            show_alert=True,
        )
        return

    if document is None:
        await callback.answer(
            "Документ отсуствует",
            show_alert=True,
        )
        return

    text = f"{document.file_name}\n\n{document.summary}"

    keyboard = build_document_keyboard(
        document_id=document_id,
        page=page,
    )

    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()
