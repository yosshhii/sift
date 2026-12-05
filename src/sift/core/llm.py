"""Groq LLM integration."""

from groq import AsyncGroq
from groq.types.chat import ChatCompletionUserMessageParam


async def generate_text(client: AsyncGroq, prompt: str, *, model: str) -> str:
    """Generate text with the configured language model."""
    message: ChatCompletionUserMessageParam = {
        "role": "user",
        "content": prompt,
    }
    chat_completion = await client.chat.completions.create(
        messages=[message],
        model=model,
    )

    text = chat_completion.choices[0].message.content

    if not text or not text.strip():
        raise RuntimeError("Groq returned no text.")

    return text
