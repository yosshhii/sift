"""Summarize text with an LLM and a TF-IDF baseline."""

import re

import numpy as np
from groq import AsyncGroq
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from sift.core import config_summarization
from sift.core.chunking import split_text
from sift.core.llm import generate_text


def split_sentences(text: str) -> list[str]:
    """Split text into sentences and drop fragments shorter than `MIN_SENTENCE_LEN`."""
    normalized = re.sub(r"(?<!\n)\n(?!\n)", " ", text.strip())
    return [
        s
        for part in config_summarization.SENT_SPLIT.split(normalized)
        if len(s := " ".join(part.split())) >= config_summarization.MIN_SENTENCE_LEN
    ]


async def summarize(text: str, *, client: AsyncGroq, model: str) -> str:
    """Generate a short bullet-point summary in the source language.

    Args:
        text: Source document.
        client: Groq client managed by the caller.
        model: Groq model ID.

    Returns:
        A summary of the document.

    Raises:
        ValueError: If the document is blank or exceeds MAX_INPUT_CHARS.
        RuntimeError: If Groq returns no usable text.
    """
    text = text.strip()
    if not text:
        raise ValueError("The document is empty.")
    if len(text) > config_summarization.MAX_INPUT_CHARS:
        raise ValueError(
            f"The document exceeds {config_summarization.MAX_INPUT_CHARS} characters."
        )

    return await generate_text(
        client=client,
        prompt=text,
        model=model,
        system_prompt=config_summarization.SYSTEM_PROMPT,
    )


async def summarize_document(
    text: str,
    *,
    client: AsyncGroq,
    model: str,
    chunk_size: int | None = None,
) -> str:
    """Summarize a document of any length with map-reduce chunking.

    Args:
        text: Source document.
        client: Groq client managed by the caller.
        model: Groq model ID.
        chunk_size: Optional chunk size override for the map stage.

    Returns:
        A final summary of the whole document.

    Raises:
        ValueError: If the document is blank.
        RuntimeError: If reduction fails to make progress or exceeds the limit.
    """
    text = text.strip()
    if not text:
        raise ValueError("The document is empty.")
    if len(text) <= config_summarization.MAX_INPUT_CHARS:
        return await summarize(text, client=client, model=model)

    size = chunk_size or config_summarization.CHUNK_SIZE
    chunks = split_text(text, chunk_size=size)
    summaries = [await summarize(chunk, client=client, model=model) for chunk in chunks]

    iterations = 0
    while True:
        combined = "\n\n".join(summaries)
        if len(combined) <= config_summarization.MAX_INPUT_CHARS:
            return await summarize(combined, client=client, model=model)
        if iterations >= config_summarization.MAX_REDUCTION_ITERATIONS:
            raise RuntimeError("Exceeded the reduction iteration limit.")
        groups = split_text(combined, chunk_size=config_summarization.MAX_INPUT_CHARS)
        if len(groups) >= len(summaries):
            raise RuntimeError("Failed to reduce the document summaries.")
        summaries = [
            await summarize(group, client=client, model=model) for group in groups
        ]
        iterations += 1


def summarize_tf_idf(text: str, k: int = 3) -> str:
    """Summarize text with the TF-IDF centroid baseline.

    Args:
        text: Source text to summarize.
        k: How many sentences to keep in the summary.

    Returns:
        The k sentences closest to the document's average TF-IDF vector,
        in their original order, one per line. If the text has k sentences
        or fewer, all of them are returned.
    """
    sentences = split_sentences(text)
    if len(sentences) <= k:
        return "\n".join(f"• {s}" for s in sentences)
    try:
        X = TfidfVectorizer(sublinear_tf=True).fit_transform(sentences)
    except ValueError:
        return "\n".join(f"• {s}" for s in sentences[:k])
    centroid = np.asarray(X.mean(axis=0))
    sims = cosine_similarity(X, centroid).ravel()
    top = sorted(np.argsort(sims)[-k:])
    return "\n".join(f"• {sentences[i]}" for i in top)
