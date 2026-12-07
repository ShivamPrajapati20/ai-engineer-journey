"""Tasks 1 + 2: embed 5 sentences, print the 5x5 cosine matrix, check dimension and truncation.

    pip install sentence-transformers
    python labs/d35-embeddings/similarity.py
First run downloads all-MiniLM-L6-v2 (~90 MB).
"""
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

sentences = [
    "The shipment of steel plates will arrive late.",        # paraphrase A
    "Our order of steel sheets is going to be delayed.",     # paraphrase B (few shared words)
    "Python lists are ordered and mutable.",                 # unrelated
    "I had biryani for dinner last night.",                  # unrelated
    "The invoice total includes 8.25% sales tax.",           # unrelated
]
emb = model.encode(sentences, normalize_embeddings=True)    # unit vectors: dot product = cosine
sim = emb @ emb.T

pd.set_option("display.width", 120)
labels = ["A late plates", "B delayed sheets", "C python", "D biryani", "E invoice tax"]
print(pd.DataFrame(sim, index=labels, columns=labels).round(2))

off_diag = sim.copy()
np.fill_diagonal(off_diag, -1)
i, j = np.unravel_index(off_diag.argmax(), sim.shape)
print(f"\nMost similar pair: {labels[i]} <-> {labels[j]} ({sim[i, j]:.2f})")

# Task 2: dimension, token limit, truncation
print(f"\nDimension: {emb.shape[1]}")
print(f"Max sequence length: {model.max_seq_length} tokens")

long_text = " ".join(["Steel plate order 4471 passed inspection."] * 40)     # well over 256 tokens
n_tokens = len(model.tokenizer(long_text)["input_ids"])
changed_end = long_text + " Actually the whole order was rejected and scrapped."
a, b = model.encode([long_text, changed_end], normalize_embeddings=True)
print(f"Long text: {n_tokens} tokens")
print(f"Cosine(long text, long text + new last sentence) = {a @ b:.4f}")
print("1.0000 means the new ending was cut off: only the first tokens are embedded.")
