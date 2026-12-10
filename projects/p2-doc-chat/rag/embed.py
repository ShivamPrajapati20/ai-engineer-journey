"""One shared embedding model, loaded once."""
from functools import lru_cache

from fastembed import SparseTextEmbedding
from qdrant_client import models
from sentence_transformers import CrossEncoder, SentenceTransformer

from rag.config import settings


@lru_cache(maxsize=1)
def embedder() -> SentenceTransformer:
    """Dense: meaning."""
    return SentenceTransformer(settings.embed_model)


@lru_cache(maxsize=1)
def sparse_embedder() -> SparseTextEmbedding:
    """Sparse BM25: exact words (IDs, codes, acronyms)."""
    return SparseTextEmbedding(settings.sparse_model)


@lru_cache(maxsize=1)
def reranker() -> CrossEncoder:
    """Reads question + chunk together and scores how well the chunk answers it."""
    return CrossEncoder(settings.reranker_model)


def to_sparse(emb) -> models.SparseVector:
    return models.SparseVector(indices=emb.indices.tolist(), values=emb.values.tolist())
