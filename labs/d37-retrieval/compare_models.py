"""Task 2: two shortlisted embedding models on ~200 chunks of my own notes, recall@3.

    python labs/d37-retrieval/compare_models.py
First run downloads bge-small-en-v1.5 (~130 MB).
"""
from sentence_transformers import SentenceTransformer

from rag_utils import QUESTIONS, fixed_chunks, load_notes, recall_at_k

chunks = fixed_chunks(load_notes(), size=500)
print(f"Corpus: {len(chunks)} chunks of 500 characters from my notes\n")

MODELS = {
    # name: (model id, prefix the model card says to put before QUERIES)
    "all-MiniLM-L6-v2": ("sentence-transformers/all-MiniLM-L6-v2", ""),
    "bge-small-en-v1.5": ("BAAI/bge-small-en-v1.5", "Represent this sentence for searching relevant passages: "),
}

print(f"{'Model':<20}{'Dim':>5}{'Max tokens':>12}{'Recall@3':>10}   per question")
for name, (model_id, query_prefix) in MODELS.items():
    model = SentenceTransformer(model_id)
    chunk_emb = model.encode(chunks, normalize_embeddings=True, batch_size=32)
    query_emb = model.encode([query_prefix + q for q, _ in QUESTIONS], normalize_embeddings=True)
    recall, hits = recall_at_k(chunk_emb, chunks, query_emb)
    marks = "".join("✓" if h else "✗" for h in hits)
    print(f"{name:<20}{chunk_emb.shape[1]:>5}{model.max_seq_length:>12}{recall:>10.0%}   {marks}")
