"""load -> split -> embed -> upsert to Qdrant. Run once (or after the documents change)."""
import re
from pathlib import Path

from qdrant_client import QdrantClient, models

from rag.config import settings
from rag.embed import embedder, sparse_embedder, to_sparse

HEADING = re.compile(r"^#{1,6} (.+)$", re.M)


def load(docs_dir: Path) -> list[tuple[str, str]]:
    """(file name, text) for every markdown document, skipping the revision summary."""
    return [(p.name, p.read_text(encoding="utf-8"))
            for p in sorted(docs_dir.glob("*.md")) if p.name != "revision.md"]


def split(name: str, text: str) -> list[dict]:
    """Fixed-size chunks with overlap; each chunk keeps its source and nearest heading."""
    step = settings.chunk_size - settings.chunk_overlap
    headings = [(m.start(), m.group(1)) for m in HEADING.finditer(text)]
    chunks = []
    for start in range(0, len(text), step):
        piece = text[start:start + settings.chunk_size]
        if not piece.strip():
            continue
        above = [h for pos, h in headings if pos <= start] or [name]
        chunks.append({"text": piece, "source": name, "heading": above[-1], "start": start})
    return chunks


def main() -> None:
    chunks = [c for name, text in load(settings.docs_dir) for c in split(name, text)]
    texts = [c["text"] for c in chunks]
    vectors = embedder().encode(texts, normalize_embeddings=True, batch_size=32)
    sparse = [to_sparse(e) for e in sparse_embedder().embed(texts)]

    db = QdrantClient(path=str(settings.db_path))
    if db.collection_exists(settings.collection):
        db.delete_collection(settings.collection)
    db.create_collection(
        settings.collection,
        vectors_config={"dense": models.VectorParams(size=vectors.shape[1], distance=models.Distance.COSINE)},
        sparse_vectors_config={"bm25": models.SparseVectorParams(modifier=models.Modifier.IDF)},
    )
    db.upsert(settings.collection, points=[
        models.PointStruct(id=i, vector={"dense": v.tolist(), "bm25": sp}, payload={**c, "chunk_id": i})
        for i, (v, sp, c) in enumerate(zip(vectors, sparse, chunks))])
    print(f"Ingested {len(chunks)} chunks from {len({c['source'] for c in chunks})} documents "
          f"into '{settings.collection}' (dense {vectors.shape[1]} dims + BM25 sparse)")
    db.close()


if __name__ == "__main__":
    main()
