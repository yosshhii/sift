"""Handle documents uploaded to the sift bot."""

from io import BytesIO

from aiogram import Bot, F, Router
from aiogram.types import Message
from groq import APIError, AsyncGroq

from sift.core import extract_txt, summarize

document_router = Router()


@document_router.message(F.document)
async def process_document_message(
    message: Message, bot: Bot, llm_client: AsyncGroq, llm_model: str
):
    """Read a UTF-8 TXT file sent to the bot and generate a summary."""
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

    answer_message = await message.answer("⏳ Составляю конспект…")

    try:
        summarized_text = await summarize(text, client=llm_client, model=llm_model)
        await answer_message.edit_text(summarized_text)
    except ValueError:
        await answer_message.edit_text(
            "Документ либо пустой, либо в нем больше 30000 символов. \nПришлите другой документ."
        )
    except (RuntimeError, APIError):
        await answer_message.edit_text("Произошла ошибка, попробуйте еще раз")
