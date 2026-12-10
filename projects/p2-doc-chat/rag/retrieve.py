"""The 6 steps one retriever call hides: embed query -> ANN search -> filter -> score -> rank -> (assemble: context.py).

Modes
- dense : vector search only (meaning)
- hybrid: dense + BM25 sparse (exact words), fused with Reciprocal Rank Fusion
- rerank: retrieve `candidates` (20) wide, then a cross-encoder rescores and keeps top_k (5)
"""
import atexit
from dataclasses import dataclass

from qdrant_client import QdrantClient, models

from rag.config import settings
from rag.embed import embedder, reranker, sparse_embedder, to_sparse


@dataclass
class Hit:
    score: float          # final score: cosine (dense), RRF (hybrid) or cross-encoder (reranked)
    text: str
    source: str
    heading: str
    start: int
    chunk_id: int
    kind: str = "cosine"  # which scale `score` is on: "cosine", "rrf" or "rerank"


_db: QdrantClient | None = None


def db() -> QdrantClient:
    global _db
    if _db is None:
        _db = QdrantClient(path=str(settings.db_path))
        atexit.register(_db.close)            # close before Python shuts down (avoids a noisy ImportError)
    return _db


def _search(question: str, mode: str, limit: int, flt: models.Filter | None) -> list[Hit]:
    dense = embedder().encode(settings.query_prefix + question, normalize_embeddings=True).tolist()   # 1. embed query
    if mode == "dense":
        res = db().query_points(settings.collection, query=dense, using="dense",                    # 2. ANN search
                                query_filter=flt, limit=limit, with_payload=True)
    else:
        sparse = to_sparse(next(iter(sparse_embedder().query_embed(question))))
        res = db().query_points(
            settings.collection,
            prefetch=[models.Prefetch(query=dense, using="dense", filter=flt, limit=limit),
                      models.Prefetch(query=sparse, using="bm25", filter=flt, limit=limit)],
            query=models.FusionQuery(fusion=models.Fusion.RRF),                                     # fuse the two rankings
            limit=limit, with_payload=True,
        )
    kind = "cosine" if mode == "dense" else "rrf"
    return [Hit(p.score, p.payload["text"], p.payload["source"], p.payload["heading"],               # 4. score
                p.payload["start"], p.payload.get("chunk_id", p.id), kind) for p in res.points]


def retrieve(question: str, source: str | None = None, mode: str | None = None,
             rerank: bool | None = None) -> list[Hit]:
    mode = mode or settings.retrieve_mode
    rerank = settings.rerank if rerank is None else rerank
    flt = (models.Filter(must=[models.FieldCondition(key="source", match=models.MatchValue(value=source))])
           if source else None)                                                                     # 3. filter (pre-filter)
    hits = _search(question, mode, settings.candidates if rerank else settings.top_k, flt)
    if rerank and hits:
        scores = reranker().predict([(question, h.text) for h in hits])
        for h, s in zip(hits, scores):
            h.score, h.kind = float(s), "rerank"
        hits = sorted(hits, key=lambda h: h.score, reverse=True)[: settings.top_k]
    return sorted(hits, key=lambda h: h.score, reverse=True)                                        # 5. rank
