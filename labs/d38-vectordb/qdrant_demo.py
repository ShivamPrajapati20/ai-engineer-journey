"""Day 38: my notes in a real vector database (Qdrant), with payload and filters.

Uses Qdrant's local mode: same API as the Docker server, stored in a folder, no Docker needed.
    pip install qdrant-client
    python labs/d38-vectordb/qdrant_demo.py
"""
import re
import sys
import warnings
from pathlib import Path

from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "d37-retrieval"))
from rag_utils import NOTES, WINNER_MODEL, WINNER_QUERY_PREFIX, winning_chunks  # noqa: E402  (Day 37 winner)

HEADING = re.compile(r"^#{1,6} (.+)$", re.M)


def load_points() -> list[dict]:
    """Chunk each note separately so every chunk knows its source, day and nearest heading."""
    points = []
    for path in sorted(NOTES.glob("d*.md")):
        text = path.read_text(encoding="utf-8")
        day = int(re.match(r"d(\d+)", path.stem).group(1))
        for chunk in winning_chunks(text):
            start = text.find(chunk[:80])
            # last full heading that starts at or before the chunk (searching the whole text, so a
            # heading cut in half by the chunk boundary isn't read as "Conc")
            above = [m.group(1) for m in HEADING.finditer(text) if m.start() <= start] or [path.stem]
            points.append({"text": chunk, "source": path.name, "day": day, "heading": above[-1]})
    return points


points = load_points()
model = SentenceTransformer(WINNER_MODEL)
vectors = model.encode([p["text"] for p in points], normalize_embeddings=True, batch_size=32)

# 1. Collection: vector size must match the model (384), distance = cosine
db = QdrantClient(path=str(Path(__file__).resolve().parent / "qdrant_data"))
if db.collection_exists("notes"):
    db.delete_collection("notes")
db.create_collection("notes", vectors_config=models.VectorParams(size=vectors.shape[1], distance=models.Distance.COSINE))

# 2. Upsert: one point = id + vector + payload (metadata)
db.upsert("notes", points=[models.PointStruct(id=i, vector=v.tolist(), payload=p)
                            for i, (v, p) in enumerate(zip(vectors, points))])
# Index the payload fields we filter on (makes filtered search fast on a Qdrant server;
# local mode ignores it and warns, so the warning is silenced here)
with warnings.catch_warnings():
    warnings.simplefilter("ignore", UserWarning)
    db.create_payload_index("notes", "source", models.PayloadSchemaType.KEYWORD)
    db.create_payload_index("notes", "day", models.PayloadSchemaType.INTEGER)
print(f"Loaded {db.count('notes').count} points ({vectors.shape[1]} dims) from {len({p['source'] for p in points})} notes\n")


def search(question: str, flt: models.Filter | None = None, k: int = 3):
    q = model.encode(WINNER_QUERY_PREFIX + question, normalize_embeddings=True).tolist()
    return db.query_points("notes", query=q, query_filter=flt, limit=k, with_payload=True).points


def show(title: str, hits) -> None:
    print(f"--- {title}")
    for h in hits:
        print(f"   {h.score:.3f}  {h.payload['source']:<22} day {h.payload['day']:>2} | {h.payload['heading'][:50]}")
    if not hits:
        print("   (no results)")


Q = "How do I stop the model from making things up?"

# 3. Plain semantic search: results come back WITH their metadata
show(f"No filter: {Q}", search(Q))

# 4. Filter to one source document
only_d31 = models.Filter(must=[models.FieldCondition(key="source", match=models.MatchValue(value="d31-prompts.md"))])
hits = search(Q, only_d31)
show("Filter: source == d31-prompts.md", hits)
assert all(h.payload["source"] == "d31-prompts.md" for h in hits), "a chunk from another document leaked in"
print("   ✓ every result is from d31-prompts.md")

# 5. Filter to a range (days 11 to 19 = classic ML), like a date range
ml_days = models.Filter(must=[models.FieldCondition(key="day", range=models.Range(gte=11, lte=19))])
hits = search(Q, ml_days)
show("Filter: day between 11 and 19", hits)
assert all(11 <= h.payload["day"] <= 19 for h in hits)
print("   ✓ every result is from days 11 to 19")

# 6. Pre-filter (Qdrant) vs post-filter (search first, then drop)
post = [h for h in search(Q, k=3) if 11 <= h.payload["day"] <= 19]
show("POST-filter: top 3 overall, THEN keep days 11 to 19", post)
print(f"\nPre-filter returned {len(hits)} results; post-filter returned {len(post)}.")
print("Post-filtering throws away hits after ranking, so it can return fewer than k (even 0).")

db.close()   # close cleanly (avoids a harmless error at interpreter shutdown)
