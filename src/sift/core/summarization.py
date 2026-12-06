"""Summarize text with an LLM and a TF-IDF baseline."""

import os
import re

import numpy as np
from openai import AsyncOpenAI
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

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


async def summarize(text: str) -> str:
    """Summarize text with an LLM and a TF-IDF baseline."""
    text = text.strip()
    if not text:
        return ""
    if len(text) >= MAX_INPUT_CHARS:
        text = text[:MAX_INPUT_CHARS]
    api_key = os.getenv("GROQ_API_TOKEN", "").strip()
    if not api_key:
        raise RuntimeError("API_KEY is not set: please add your API_KEY")
    model = os.getenv("GROQ_MODEL", "").strip().strip('"')
    if not model:
        raise RuntimeError("MODEL is not set: please add your model")
    async with AsyncOpenAI(
        api_key=api_key, base_url="https://api.groq.com/openai/v1"
    ) as client:
        response = await client.chat.completions.create(
            model=model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Сделай краткий конспект следующего текста:\n\n{text}",
                },
            ],
        )
    content = response.choices[0].message.content
    return content.strip() if content else ""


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
