"""Summarize text with an LLM and a TF-IDF baseline."""

import re

import numpy as np
from groq import AsyncGroq
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from sift.core.llm import generate_text

SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+|\n\s*\n+")
MIN_SENTENCE_LEN = 20
MAX_INPUT_CHARS = 30_000
SYSTEM_PROMPT = (
    "Ты делаешь краткий конспект текста.\n"
    "Правила:\n"
    "1. Верни от 3 до 5 пунктов, каждый с новой строки, начиная с «• ».\n"
    "2. Пиши на том же языке, что и исходный текст.\n"
    "3. Используй только информацию из текста: ничего не добавляй от себя, "
    "не придумывай цифры, имена и причины.\n"
    "4. Каждый пункт: одна законченная мысль в 1–2 предложения.\n"
    "5. Без вступлений и заключений, только пункты."
)


def split_sentences(text: str) -> list[str]:
    """Split text into sentences and drop fragments shorter than `MIN_SENTENCE_LEN`."""
    normalized = re.sub(r"(?<!\n)\n(?!\n)", " ", text.strip())
    return [
        s
        for part in SENT_SPLIT.split(normalized)
        if len(s := " ".join(part.split())) >= MIN_SENTENCE_LEN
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
    if len(text) > MAX_INPUT_CHARS:
        raise ValueError(f"The document exceeds {MAX_INPUT_CHARS} characters.")

    return await generate_text(
        client=client,
        prompt=text,
        model=model,
        system_prompt=SYSTEM_PROMPT,
    )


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
