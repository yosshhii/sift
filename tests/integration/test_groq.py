"""Check that the Sift LLM client can reach Groq."""

import asyncio
import os

import pytest
from groq import AsyncGroq

from sift.core.llm import generate_text


@pytest.mark.skipif(
    not os.getenv("GROQ_API_TOKEN"),
    reason="GROQ_API_TOKEN is required for the live test.",
)
def test_generate_text_returns_text_from_groq() -> None:
    """Verify that Groq returns a non-empty text response."""

    async def request_text() -> str:
        async with AsyncGroq(
            api_key=os.environ["GROQ_API_TOKEN"],
            timeout=20.0,
        ) as client:
            request_result = await generate_text(
                client=client,
                prompt="Reply with one word: OK",
                model=os.environ["GROQ_MODEL"],
            )
            return request_result

    result = asyncio.run(request_text())
    assert isinstance(result, str)
    assert result.strip()
