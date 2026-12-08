"""Tasks 3 + 4: chunk the same notes three ways, inspect them, and measure recall@3 for each.

    python labs/d37-retrieval/chunking.py [model-id]
Default model: the one that won compare_models.py (pass another id to try it).
"""
import sys

from sentence_transformers import SentenceTransformer

from rag_utils import QUESTIONS, fixed_chunks, heading_chunks, load_notes, recall_at_k

MODEL_ID = sys.argv[1] if len(sys.argv) > 1 else "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: " if "bge" in MODEL_ID else ""

text = load_notes()
STRATEGIES = {
    "fixed 500 chars": fixed_chunks(text, 500),
    "fixed 1500, overlap 200": fixed_chunks(text, 1500, overlap=200),
    "split on headings": heading_chunks(text),
}

# Task 3: look at the chunks
for name, chunks in STRATEGIES.items():
    sizes = [len(c) for c in chunks]
    print(f"\n===== {name}: {len(chunks)} chunks, {min(sizes)} to {max(sizes)} chars =====")
    for c in chunks[40:45]:                                    # 5 chunks from the middle
        flat = c.replace("\n", " / ")
        print(f"  START: {flat[:70]!r}\n    END: {flat[-70:]!r}")

# Task 4: measure
model = SentenceTransformer(MODEL_ID)
query_emb = model.encode([QUERY_PREFIX + q for q, _ in QUESTIONS], normalize_embeddings=True)
print(f"\nModel: {MODEL_ID} (max {model.max_seq_length} tokens; longer chunks are cut)")
print(f"{'Strategy':<26}{'Chunks':>7}{'Recall@3':>10}   per question")
for name, chunks in STRATEGIES.items():
    emb = model.encode(chunks, normalize_embeddings=True, batch_size=32)
    recall, hits = recall_at_k(emb, chunks, query_emb)
    print(f"{name:<26}{len(chunks):>7}{recall:>10.0%}   {''.join('✓' if h else '✗' for h in hits)}")
