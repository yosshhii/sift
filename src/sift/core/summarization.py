"""Summarize text with an LLM and a TF-IDF baseline."""

import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def split_sentences(text: str) -> list[str]:
    """Split text into sentences."""
    SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+|\n+")
    return [s.strip() for s in SENT_SPLIT.split(text)]


def summarize_tf_idf(text: str, k: int = 3) -> str:
    """Summarize text with the TF-IDF centroid baseline.

    Args:
        text: Source text to summarize.
        k: Sentence sampling counter.

    Returns:
        Up to three sentences in the original order, one per line.
    """
    sentences = split_sentences(text)
    if len(sentences) <= k:
        return "\n".join(sentences)
    try:
        X = TfidfVectorizer(sublinear_tf=True).fit_transform(sentences)
    except ValueError:
        return "\n".join(sentences[:k])
    centroid = np.asarray(X.mean(axis=0))
    sims = cosine_similarity(X, centroid).ravel()
    top = sorted(np.argsort(sims)[-k:])
    return "\n".join(sentences[i] for i in top)
