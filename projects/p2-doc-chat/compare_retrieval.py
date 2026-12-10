"""Days 41-42: score retrieval on the 30-question eval set (27 answerable).

dense top-5  vs  hybrid (dense + BM25, RRF) top-5  vs  hybrid top-20 -> cross-encoder rerank -> top-5
    python projects/p2-doc-chat/compare_retrieval.py
No LLM calls, no API cost.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rag.retrieve import retrieve  # noqa: E402

TESTSET = Path(__file__).resolve().parents[2] / "evals" / "rag_testset.jsonl"
rows = [json.loads(line) for line in TESTSET.read_text(encoding="utf-8").splitlines() if line.strip()]
answerable = [r for r in rows if r["answer_phrases"]]

CONFIGS = {"dense top-5": ("dense", False), "hybrid top-5": ("hybrid", False),
           "hybrid top-20 → rerank top-5": ("hybrid", True)}

retrieve(answerable[0]["question"], mode="hybrid", rerank=True)     # warm-up: load all models once

results, per_q = {}, {}
for name, (mode, rerank) in CONFIGS.items():
    hits_ok, lat = [], []
    for r in answerable:
        t0 = time.perf_counter()
        hits = retrieve(r["question"], mode=mode, rerank=rerank)
        lat.append((time.perf_counter() - t0) * 1000)
        found = " ".join(h.text for h in hits)
        hits_ok.append(all(p in found for p in r["answer_phrases"]))   # every needed fact is in the top 5
    results[name] = (np.mean(hits_ok), np.percentile(lat, 95), np.mean(lat))
    per_q[name] = hits_ok

print(f"{'Retrieval':<32}{'recall@5':>10}{'p95 ms':>9}{'mean ms':>9}")
for name, (rec, p95, mean) in results.items():
    print(f"{name:<32}{rec:>10.0%}{p95:>9.0f}{mean:>9.0f}")

names = list(CONFIGS)
print("\nQuestions dense misses but hybrid finds (need an exact term):")
for r, d, h in zip(answerable, per_q[names[0]], per_q[names[1]]):
    if h and not d:
        print(f"  {r['id']}: {r['question']}")
print("\nStill missed after reranking:")
for r, ok in zip(answerable, per_q[names[2]]):
    if not ok:
        print(f"  {r['id']}: {r['question']}  (needs {r['answer_phrases']})")
