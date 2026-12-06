"""Handle documents uploaded to the sift bot."""

from io import BytesIO

from aiogram import Bot, F, Router
from aiogram.types import Message

from sift.core.ingest import extract_txt

document_router = Router()


@document_router.message(F.document)
async def process_document_message(message: Message, bot: Bot):
    """Read a UTF-8 TXT file sent to the bot."""
    document = message.document
    if not document:
        return

    file_name = document.file_name or ""
    if not file_name.lower().endswith(".txt"):
        await message.answer("Пришли файл в формате TXT.")
        return

    with BytesIO() as buffer:
        await bot.download(document.file_id, destination=buffer)
        content = buffer.getvalue()

    try:
        text = extract_txt(content)
    except UnicodeDecodeError:
        await message.answer("Сохрани TXT в кодировке UTF-8 и пришли его еще раз.")
        return

    await message.answer(f"Прочитал {file_name} — {len(text)} символов.")
