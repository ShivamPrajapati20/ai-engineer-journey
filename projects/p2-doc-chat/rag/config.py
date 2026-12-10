"""Settings for the document chat. API key from this project's .env, or Project 1's if missing."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]                 # projects/p2-doc-chat
REPO = ROOT.parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(REPO / "projects" / "p1-chat-api" / ".env", ROOT / ".env"),   # later file wins
        env_file_encoding="utf-8", extra="ignore",
    )
    anthropic_api_key: str
    llm_model: str = "claude-haiku-5-5"
    embed_model: str = "BAAI/bge-small-en-v1.5"               # Day 37 winner
    query_prefix: str = "Represent this sentence for searching relevant passages: "
    docs_dir: Path = REPO / "notes"                           # my own documents
    db_path: Path = ROOT / "qdrant_data"
    collection: str = "docs"
    chunk_size: int = 1500                                     # Day 37 winner: 1500 chars, 200 overlap
    chunk_overlap: int = 200
    sparse_model: str = "Qdrant/bm25"                          # keyword side of hybrid search (Day 42)
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    retrieve_mode: str = "hybrid"                              # "dense" or "hybrid" (dense + BM25, RRF fusion)
    rerank: bool = True                                        # retrieve wide (candidates), rerank narrow (top_k)
    candidates: int = 20
    top_k: int = 5                                             # context policy, see rag/context.py
    min_score: float = 0.45                                    # floor for cosine scores (no reranker)
    min_rerank_score: float | None = None                      # floor for reranker scores (tuned on Day 44)
    context_char_budget: int = 8000                            # ~2,000 tokens: fits k=5 chunks of 1,500 chars


settings = Settings()
