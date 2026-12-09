"""The 6 steps one retriever call hides: embed query -> ANN search -> filter -> score -> rank -> (assemble: context.py)."""
import atexit
from dataclasses import dataclass

from qdrant_client import QdrantClient, models

from rag.config import settings
from rag.embed import embedder


@dataclass
class Hit:
    score: float
    text: str
    source: str
    heading: str
    start: int


_db: QdrantClient | None = None


def db() -> QdrantClient:
    global _db
    if _db is None:
        _db = QdrantClient(path=str(settings.db_path))
        atexit.register(_db.close)            # close before Python shuts down (avoids a noisy ImportError)
    return _db


def retrieve(question: str, source: str | None = None) -> list[Hit]:
    q = embedder().encode(settings.query_prefix + question, normalize_embeddings=True).tolist()   # 1. embed query
    flt = (models.Filter(must=[models.FieldCondition(key="source", match=models.MatchValue(value=source))])
           if source else None)                                                                   # 3. filter (pre-filter)
    points = db().query_points(settings.collection, query=q, query_filter=flt,                  # 2. ANN search
                               limit=settings.top_k, with_payload=True).points
    hits = [Hit(p.score, p.payload["text"], p.payload["source"], p.payload["heading"], p.payload["start"])
            for p in points]                                                                      # 4. score (cosine)
    return sorted(hits, key=lambda h: h.score, reverse=True)                                      # 5. rank
