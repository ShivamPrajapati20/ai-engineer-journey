"""One shared embedding model, loaded once."""
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from rag.config import settings


@lru_cache(maxsize=1)
def embedder() -> SentenceTransformer:
    return SentenceTransformer(settings.embed_model)
