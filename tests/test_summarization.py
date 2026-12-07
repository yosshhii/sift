"""Check the Groq request and document limits without network access."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from sift.core.llm import generate_text
from sift.core.summarization import MAX_INPUT_CHARS, SYSTEM_PROMPT, summarize


def _client(content: str | None) -> Mock:
    """Build a client stub that records requests and returns one completion."""
    choice = SimpleNamespace(message=SimpleNamespace(content=content))
    client = Mock()
    client.chat.completions.create = AsyncMock(
        return_value=SimpleNamespace(choices=[choice])
    )
    return client


def test_summary_request() -> None:
    """Send the complete document at the exact limit with system instructions."""
    client = _client("  Summary  ")
    text = "a" * MAX_INPUT_CHARS
    result = asyncio.run(summarize(text, client=client, model="test"))
    assert result == "Summary"
    client.chat.completions.create.assert_awaited_once_with(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        model="test",
        temperature=0.2,
    )


@pytest.mark.parametrize(
    "text", ["  ", "a" * (MAX_INPUT_CHARS + 1)], ids=["blank", "long"]
)
def test_invalid_document(text: str) -> None:
    """Reject invalid documents before sending a request."""
    client = _client("Unused")
    with pytest.raises(ValueError):
        asyncio.run(summarize(text, client=client, model="test"))
    client.chat.completions.create.assert_not_awaited()


@pytest.mark.parametrize("content", [None, "  "])
def test_empty_response(content: str | None) -> None:
    """Omit absent system instructions and reject empty responses."""
    client = _client(content)
    with pytest.raises(RuntimeError, match="Groq returned no text"):
        asyncio.run(generate_text(client, "Hello", model="test"))
    assert client.chat.completions.create.await_args.kwargs["messages"] == [
        {"role": "user", "content": "Hello"}
    ]
