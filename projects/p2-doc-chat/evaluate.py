"""Day 39 Task 4: 10 questions (5 direct, 3 need two chunks, 2 unanswerable) -> results.json.

    python projects/p2-doc-chat/evaluate.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rag.answer import ask  # noqa: E402

QUESTIONS = [
    ("direct", "Which steel heat failed because of low chromium?", ["9K1204"]),
    ("direct", "What validation RMSE did the house price model reach after one-hot encoding the neighborhood?", ["31,862"]),
    ("direct", "What recall@3 did bge-small with 1500-character chunks and 200 overlap reach?", ["100%"]),
    ("direct", "What is the canary string in the system prompt for?", ["leak"]),
    ("direct", "How many results did pre-filtering and post-filtering return in the vector DB test?", ["3", "0"]),
    ("combine", "On churn, did logistic regression or HistGradientBoosting have the higher AUC, and which model did I keep as the bar?", ["0.842", "0.835"]),
    ("combine", "How did Project 1's system prompt change from v2 to v3, and what did v2 add over v1?", ["I don't know", "10/10"]),
    ("combine", "Which two evaluation bugs did I hit: one caused by max_tokens and one by a strict checker?", ["max_tokens", "Pinecrest"]),
    ("unanswerable", "Which RVO Steel customer placed the most orders last year?", ["I don't know"]),
    ("unanswerable", "Which GPU did I use to fine-tune my model?", ["I don't know"]),
]

rows = []
for kind, q, must in QUESTIONS:
    a = ask(q)
    ok = all(m.lower() in a.text.lower() for m in must)
    rows.append({"kind": kind, "question": q, "expected_phrases": must, "auto_pass": ok, "answer": a.text,
                 "sources": [f"S{i} {h.source} | {h.heading} ({h.score:.3f})" for i, h in enumerate(a.sources, 1)],
                 "cited": a.cited})
    first = a.text.splitlines()[0][:110]
    print(f"{'PASS' if ok else 'CHECK':<6}{kind:<13}{q[:60]}\n      → {first}  {['S%d' % c for c in a.cited]}")

for kind in ("direct", "combine", "unanswerable"):
    sub = [r for r in rows if r["kind"] == kind]
    print(f"{kind:<13}{sum(r['auto_pass'] for r in sub)}/{len(sub)} auto-pass")
(Path(__file__).resolve().parent / "results.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
print("Saved results.json (read every CHECK by hand)")
