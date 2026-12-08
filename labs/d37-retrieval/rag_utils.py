"""Shared pieces for Day 37: my notes as the corpus, 3 chunkers, 10 test questions, recall@k."""
import re
from pathlib import Path

import numpy as np

NOTES = Path(__file__).resolve().parents[2] / "notes"


def load_notes() -> str:
    """All my daily notes (revision.md left out: it repeats them)."""
    files = sorted(p for p in NOTES.glob("d*.md"))
    return "\n\n".join(p.read_text(encoding="utf-8") for p in files)


def fixed_chunks(text: str, size: int, overlap: int = 0) -> list[str]:
    step = size - overlap
    return [text[i:i + size] for i in range(0, len(text), step) if text[i:i + size].strip()]


def heading_chunks(text: str) -> list[str]:
    """Split before every markdown heading line (#, ##, ###...)."""
    parts = re.split(r"\n(?=#{1,6} )", text)
    return [p.strip() for p in parts if p.strip()]


# 10 questions about my own notes. A retrieved chunk is "correct" if it contains the answer phrase.
QUESTIONS = [
    ("What validation error did the house price model reach after adding the neighborhood?", "$31,862"),
    ("Which secret string sits in the system prompt so a leak can be detected?", "CANARY-7Q2X"),
    ("How many PCA components were needed to keep 90 percent of the variance?", "15 components"),
    ("Why did my invoice checker mark a correct vendor name as wrong?", "Pinecrest"),
    ("How do food delivery charges get booked in the ledger?", "Uber Eats"),
    ("Why did asking the model to think inside reasoning tags come back empty?", "reasoning_extraction"),
    ("How much text can MiniLM read before it silently cuts the rest?", "256 tokens"),
    ("What would ten thousand requests cost on the cheapest Claude model?", "$4.50"),
    ("Which steel heat had too little chromium?", "9K1204"),
    ("How did I pick the number of customer groups?", "elbow"),
]


def recall_at_k(chunk_emb: np.ndarray, chunks: list[str], query_emb: np.ndarray, k: int = 3) -> tuple[float, list[bool]]:
    hits = []
    for (_, phrase), q in zip(QUESTIONS, query_emb):
        top = np.argsort(chunk_emb @ q)[::-1][:k]
        hits.append(any(phrase in chunks[i] for i in top))
    return sum(hits) / len(hits), hits


# ---- Day 37 winner (measured on my notes, recall@3 = 100%) ----
WINNER_MODEL = "BAAI/bge-small-en-v1.5"
WINNER_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def winning_chunks(text: str) -> list[str]:
    """Fixed 1500 characters with 200 overlap: tied 100% with headings, but every chunk fits bge's
    512-token limit and there are no 27-character heading-only chunks."""
    return fixed_chunks(text, 1500, overlap=200)
