"""Day 36: cost per request on 20 realistic prompts, before and after two levers.

  baseline : system_v3 (current prompt), default effort
  lever 1  : system_v4 (same rules, ~half the length)
  lever 1+2: system_v4 + effort "low" for simple questions (Haiku 5.5 is already the smallest model,
             so the "smaller model" lever becomes "less thinking" for easy prompts)

    python labs/d36-cost/measure.py
About 60 Haiku calls, a few cents.
"""
import json
import re
import sys

import numpy as np

from client import MODEL, OUT, PROJECT, client

sys.path.insert(0, str(PROJECT))
from app.core.pricing import cost_usd  # noqa: E402
from app.core.prompting import wrap_user_input  # noqa: E402
from app.core.tools import RUNNERS, TOOLS  # noqa: E402

PROMPT = {v: (PROJECT / "prompts" / f"system_{v}.txt").read_text(encoding="utf-8") for v in ("v3", "v4")}

REQUESTS = [
    "What is RAG?",
    "What HTTP status code means rate limited?",
    "What does git stash do?",
    "What's today's date?",
    "Is JSON case sensitive?",
    "What port does Postgres use by default?",
    "What is a Docker volume?",
    "Difference between PUT and PATCH?",
    "Write a FastAPI endpoint that returns the current server time as JSON.",
    "Explain how JWT authentication works and where it can go wrong.",
    "My FastAPI app returns 422 for a POST with JSON. What are the usual causes and how do I debug it?",
    "Design a retry policy for calling an LLM API that sometimes returns 429 and 529.",
    "Compare Postgres and MongoDB for storing invoices with line items.",
    "Write a Python function that finds duplicate invoices by vendor, amount and date.",
    "Why does my Docker container exit immediately after starting?",
    "Explain the difference between threads, processes and async in Python for an API server.",
    "How should I store API keys for a service deployed on AWS?",
    "Write SQL to get the top 5 customers by total invoice amount last month.",
    "How do I stream an LLM response to a browser with Server-Sent Events?",
    "What are the trade-offs of putting business logic in database stored procedures?",
]

COMPLEX = re.compile(r"\b(explain|design|compare|why|debug|write|how should|how do i|trade-?offs?)\b", re.I)


def is_simple(prompt: str) -> bool:
    """Cheap router: short and not asking for design, debugging or code."""
    return len(prompt) <= 80 and not COMPLEX.search(prompt)


def run(prompt: str, version: str, low_effort_for_simple: bool) -> dict:
    extra = {"output_config": {"effort": "low"}} if (low_effort_for_simple and is_simple(prompt)) else {}
    messages = [{"role": "user", "content": wrap_user_input(prompt)}]
    tin = tout = 0
    for _ in range(4):                                   # same tool loop as the app
        msg = client.messages.create(model=MODEL, max_tokens=4000, system=PROMPT[version],
                                     tools=TOOLS, messages=messages, **extra)
        tin += msg.usage.input_tokens
        tout += msg.usage.output_tokens
        if msg.stop_reason != "tool_use":
            break
        results = [{"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(RUNNERS[b.name](**b.input))}
                   for b in msg.content if b.type == "tool_use"]
        messages += [{"role": "assistant", "content": msg.content}, {"role": "user", "content": results}]
    answer = "".join(b.text for b in msg.content if b.type == "text").strip()
    return {"input_tokens": tin, "output_tokens": tout, "cost_usd": cost_usd(MODEL, tin, tout),
            "simple": is_simple(prompt), "answer": answer}


CONFIGS = {"baseline (v3)": ("v3", False), "lever 1 (v4 short prompt)": ("v4", False),
           "lever 1+2 (v4 + low effort if simple)": ("v4", True)}
results = {name: [run(p, v, low) for p in REQUESTS] for name, (v, low) in CONFIGS.items()}

print(f"{'Config':<40}{'mean $':>11}{'p95 $':>11}{'total $':>10}{'in tok':>9}{'out tok':>9}")
for name, rows in results.items():
    costs = np.array([r["cost_usd"] for r in rows])
    print(f"{name:<40}{costs.mean():>11.6f}{np.percentile(costs, 95):>11.6f}{costs.sum():>10.5f}"
          f"{sum(r['input_tokens'] for r in rows):>9,}{sum(r['output_tokens'] for r in rows):>9,}")
print(f"\nSimple prompts (low effort): {sum(is_simple(p) for p in REQUESTS)}/20")

review = [{"prompt": p, **{name: results[name][i]["answer"] for name in results}} for i, p in enumerate(REQUESTS)]
(OUT / "cost_results.json").write_text(json.dumps({"runs": results, "review": review}, indent=2), encoding="utf-8")
print("Saved cost_results.json (all 20 answers side by side for the quality spot-check)")
