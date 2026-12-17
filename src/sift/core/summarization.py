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
    "Твоя задача — составить максимально информативную "
    "и лаконичную выжимку текста.\n"
    "Правила:\n"
    "1. Выдели главную идею, ключевые факты и выводы.\n"
    "2. Опускай второстепенные подробности и примеры.\n"
    "3. Не стремись сохранить все числовые данные.\n"
    "4. Каждый пункт — одна мысль, не более 15 слов.\n"
    "5. Количество пунктов — от 2 до 5 в зависимости от объёма текста.\n"
    "6. Общий объём конспекта — не более 30% исходного текста.\n"
    "7. Строго сохраняй смысл исходного текста, не делай предположений.\n"
    "8. Используй исключительно язык исходного текста. "
    "Не смешивай языки.\n"
    "9. Начинай каждый пункт с «• ».\n"
    "10. Не добавляй вступления и заключения."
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
