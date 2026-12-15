"""Check the Groq request and document limits without network access."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from sift.core import config_summarization
from sift.core.chunking import split_text
from sift.core.config_summarization import MAX_INPUT_CHARS, SYSTEM_PROMPT
from sift.core.llm import generate_text
from sift.core.summarization import summarize, summarize_document


def _client(content: str | None, *, finish_reason: str = "stop") -> Mock:
    """Build a client stub that records requests and returns one completion."""
    choice = SimpleNamespace(
        message=SimpleNamespace(content=content),
        finish_reason=finish_reason,
    )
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
        reasoning_effort="low",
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


@pytest.mark.parametrize("content", ["Partial summary", None], ids=["partial", "empty"])
def test_truncated_response(content: str | None) -> None:
    """Reject responses that hit the token limit even when no text was returned."""
    client = _client(content, finish_reason="length")
    with pytest.raises(RuntimeError, match="Groq response was truncated"):
        asyncio.run(generate_text(client, "Hello", model="test"))


def test_summarize_document_within_limit() -> None:
    """Summarize a document that fits the limit with a single request."""
    client = _client("Summary")
    text = "a" * MAX_INPUT_CHARS
    result = asyncio.run(summarize_document(text, client=client, model="test"))
    assert result == "Summary"
    client.chat.completions.create.assert_awaited_once()


def test_summarize_document_rejects_empty_text() -> None:
    """Reject blank documents before calling the LLM."""
    client = _client("Unused")
    with pytest.raises(ValueError, match="empty"):
        asyncio.run(summarize_document("  ", client=client, model="test"))
    client.chat.completions.create.assert_not_awaited()


def test_summarize_document_splits_large_document() -> None:
    """Summarize each chunk and then combine their summaries."""
    client = _client("Кратко.")
    text = "a" * (MAX_INPUT_CHARS + 1)
    result = asyncio.run(summarize_document(text, client=client, model="test"))
    assert result == "Кратко."
    assert client.chat.completions.create.await_count == len(split_text(text)) + 1


def test_summarize_document_reduces_oversized_summaries() -> None:
    """Repeat reduction when combined summaries exceed the input limit."""
    client = Mock()
    calls: list[str] = []

    async def create(*, messages: list[dict[str, str]], **_: object) -> SimpleNamespace:
        prompt = messages[-1]["content"]
        calls.append(prompt)
        content = "x" * 12_000 if len(calls) <= 4 else "Итог."
        choice = SimpleNamespace(
            message=SimpleNamespace(content=content),
            finish_reason="stop",
        )
        return SimpleNamespace(choices=[choice])

    client.chat.completions.create = AsyncMock(side_effect=create)
    text = "a" * (MAX_INPUT_CHARS + 1)
    result = asyncio.run(summarize_document(text, client=client, model="test"))
    assert result == "Итог."
    assert len(calls) == 7


def test_summarize_document_respects_iteration_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Stop when reduction needs more iterations than allowed."""
    monkeypatch.setattr(config_summarization, "MAX_REDUCTION_ITERATIONS", 1)
    client = _client("x" * 8_000)
    text = "a" * (MAX_INPUT_CHARS * 4 + 1)
    with pytest.raises(RuntimeError, match="iteration limit"):
        asyncio.run(summarize_document(text, client=client, model="test"))


def test_summarize_document_detects_no_progress() -> None:
    """Fail when reduction does not decrease the number of summaries."""
    client = _client("x" * 20_000)
    text = "a" * (MAX_INPUT_CHARS + 1)
    with pytest.raises(RuntimeError, match="Failed to reduce"):
        asyncio.run(summarize_document(text, client=client, model="test"))
