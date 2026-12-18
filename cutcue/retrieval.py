"""Caption retrieval using TF-IDF and cosine similarity."""

import math
import re
import unicodedata
from collections import Counter


def terms(text):
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c) and c != "ـ")
    words = re.findall(r"[^\W_]+", text)
    return Counter(
        t
        for word in words
        for t in ["=" + word] + [word[i : i + 3] for i in range(len(word) - 2)]
    )


def build_ranker(rows):
    """Build a scorer that returns (score, cut) pairs in descending order."""
    docs = [terms(re.sub(r"^\d+\s+", "", r["caption"])) for r in rows]
    df = Counter(term for doc in docs for term in doc)

    def vector(counts):
        weights = {
            t: n * (1 + math.log((1 + len(rows)) / (1 + df[t]))) for t, n in counts.items()
        }
        norm = math.sqrt(sum(v * v for v in weights.values())) or 1
        return {t: v / norm for t, v in weights.items()}

    index = [vector(d) for d in docs]

    def rank(query):
        q = vector(terms(query))
        scores = [(sum(v * d.get(t, 0) for t, v in q.items()), r) for d, r in zip(index, rows)]
        return sorted(((s, r) for s, r in scores if s > 0), key=lambda pair: -pair[0])

    return rank
