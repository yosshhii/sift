"""Split long documents into chunks for hierarchical summarization."""

import re

from sift.core import config_summarization


def _split_keeping_separators(text: str, pattern: re.Pattern[str]) -> list[str]:
    parts = pattern.split(text)
    units = [
        parts[i] + (parts[i + 1] if i + 1 < len(parts) else "")
        for i in range(0, len(parts), 2)
    ]
    return [unit for unit in units if unit]


def _split_into_units(text: str) -> list[str]:
    units: list[str] = []
    for paragraph in _split_keeping_separators(
        text, config_summarization.CHUNK_PARAGRAPH_SPLIT
    ):
        units.extend(
            _split_keeping_separators(
                paragraph, config_summarization.CHUNK_SENTENCE_SPLIT
            )
        )
    return units


def _hard_split(unit: str, chunk_size: int) -> list[str]:
    pieces: list[str] = []
    while len(unit) > chunk_size:
        cut = unit.rfind(" ", 0, chunk_size + 1)
        if cut <= 0:
            cut = chunk_size
        pieces.append(unit[:cut])
        unit = unit[cut:]
    if unit:
        pieces.append(unit)
    return pieces


def split_text(
    text: str, *, chunk_size: int = config_summarization.CHUNK_SIZE
) -> list[str]:
    """Split text into chunks that fit the limit without losing content.

    Args:
        text: Text to split.
        chunk_size: Maximum length of each chunk in characters.

    Returns:
        Chunks whose concatenation equals the original text.

    Raises:
        ValueError: If chunk_size is not positive.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    current = ""
    for unit in _split_into_units(text):
        if len(unit) > chunk_size:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_hard_split(unit, chunk_size))
            continue
        if len(current) + len(unit) > chunk_size:
            chunks.append(current)
            current = unit
        else:
            current += unit
    if current:
        chunks.append(current)
    return chunks
