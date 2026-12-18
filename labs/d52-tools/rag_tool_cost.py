"""Day 52 Task 3: retriever as a tool. Always-retrieve vs let-the-model-decide on 10 questions (3 need no search).

    python labs/d52-tools/rag_tool_cost.py
"""
import sys
from pathlib import Path

from client import MODEL, PROJECT, client
from loop import run_agent
from tools import SearchDocumentsArgs, TOOLS, search_documents

sys.path.insert(0, str(PROJECT))
from app.core.pricing import cost_usd  # noqa: E402

QUESTIONS = [
    ("Which steel heat failed because of low chromium?", True),
    ("What validation RMSE did the house price model reach after one-hot encoding Neighborhood?", True),
    ("How many PCA components kept 90% of the variance?", True),
    ("What refusal category did I hit when asking for reasoning tags?", True),
    ("What recall@3 did bge with 1500/200 chunks reach?", True),
    ("What AUC did the leaky ChurnReason column give?", True),
    ("How many output tokens did my date agent use without tools?", True),
    ("What is 17 times 23?", False),
    ("Say hello in Spanish.", False),
    ("What does HTTP status 404 mean?", False),
]
SEARCH_ONLY = [t for t in TOOLS if t["name"] == "search_documents"]
SYSTEM = "Answer briefly. Use the search tool only when the answer depends on Shivam's notes."

always = decide = 0.0
print(f"{'Question':<62}{'needs':>6}{'searched?':>11}{'always $':>11}{'decide $':>11}")
for q, needs in QUESTIONS:
    # A: always retrieve, then answer with the passages in the prompt
    ctx = search_documents(SearchDocumentsArgs(query=q, top_k=3))
    prompt = "Passages:\n" + "\n\n".join(f"[{c['source']}] {c['passage']}" for c in ctx) + f"\n\nQuestion: {q}"
    resp = client.messages.create(model=MODEL, max_tokens=4000, system="Answer briefly.",
                                  messages=[{"role": "user", "content": prompt}])
    a_cost = cost_usd(MODEL, resp.usage.input_tokens, resp.usage.output_tokens)
    # B: the model decides whether to search
    r = run_agent(q, tools=SEARCH_ONLY, system=SYSTEM)
    b_cost = cost_usd(MODEL, r.input_tokens, r.output_tokens)
    always, decide = always + a_cost, decide + b_cost
    print(f"{q[:60]:<62}{'yes' if needs else 'no':>6}{('yes' if r.tool_calls else 'no'):>11}{a_cost:>11.6f}{b_cost:>11.6f}")
print(f"\nTotal: always-retrieve ${always:.6f} | model decides ${decide:.6f}")
