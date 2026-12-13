"""Groq LLM integration."""

from groq import AsyncGroq
from groq.types.chat import ChatCompletionMessageParam


async def generate_text(
    client: AsyncGroq,
    prompt: str,
    *,
    model: str,
    system_prompt: str | None = None,
    temperature: float = 0.2,
) -> str:
    """Generate text with Groq using optional system instructions.

    Raises:
        RuntimeError: If Groq returns no usable text.
    """
    messages: list[ChatCompletionMessageParam] = []
    if system_prompt and system_prompt.strip():
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    completion = await client.chat.completions.create(
        messages=messages,
        model=model,
        temperature=temperature,
        reasoning_effort="low",
    )
    text = completion.choices[0].message.content if completion.choices else None
    if not text or not text.strip():
        raise RuntimeError("Groq returned no text.")

    return text.strip()
