"""Task 4: a tool the model can't do reliably by itself: business-day arithmetic.

Same 6 questions, without and with the tool, checked against Python.
    python labs/d32-tools/date_agent.py
"""
import json
from datetime import date, timedelta

import numpy as np

from client import MODEL, OUT, client


def business_days_between(start: str, end: str) -> int:
    """Mon-Fri days from start (inclusive) to end (exclusive)."""
    return int(np.busday_count(start, end))


def add_business_days(start: str, days: int) -> str:
    return str(np.busday_offset(start, days, roll="forward"))


TOOLS = [
    {"name": "business_days_between",
     "description": "Count Monday-Friday days from start (inclusive) to end (exclusive). Dates are YYYY-MM-DD.",
     "input_schema": {"type": "object", "properties": {"start": {"type": "string"}, "end": {"type": "string"}},
                      "required": ["start", "end"]}},
    {"name": "add_business_days",
     "description": "Date that is N Monday-Friday days after start (YYYY-MM-DD). Returns YYYY-MM-DD.",
     "input_schema": {"type": "object", "properties": {"start": {"type": "string"}, "days": {"type": "integer"}},
                      "required": ["start", "days"]}},
]
FUNCS = {"business_days_between": business_days_between, "add_business_days": add_business_days}

QUESTIONS = [
    ("How many business days (Mon-Fri) from 2026-03-02 (inclusive) to 2026-11-17 (exclusive)?",
     str(business_days_between("2026-03-02", "2026-11-17"))),
    ("How many business days from 2026-01-05 (inclusive) to 2027-02-26 (exclusive)?",
     str(business_days_between("2026-01-05", "2027-02-26"))),
    ("An invoice is due 45 business days after 2026-12-07. What is the due date (YYYY-MM-DD)?",
     add_business_days("2026-12-07", 45)),
    ("What date is 137 business days after 2026-02-16 (YYYY-MM-DD)?",
     add_business_days("2026-02-16", 137)),
    ("How many business days from 2026-07-01 (inclusive) to 2026-12-24 (exclusive)?",
     str(business_days_between("2026-07-01", "2026-12-24"))),
    ("What date is 250 business days after 2026-05-11 (YYYY-MM-DD)?",
     add_business_days("2026-05-11", 250)),
]
SYSTEM = "Answer with only the final answer: a number or a YYYY-MM-DD date. No other text."


def run(question: str, use_tools: bool) -> str:
    messages = [{"role": "user", "content": question}]
    for _ in range(5):                                         # the agent loop
        kwargs = {"tools": TOOLS} if use_tools else {}
        resp = client.messages.create(model=MODEL, max_tokens=4000, system=SYSTEM, messages=messages, **kwargs)
        if resp.stop_reason != "tool_use":
            text = "".join(b.text for b in resp.content if b.type == "text").strip()
            return text or f"[no text, stop_reason={resp.stop_reason}]"   # never hide an empty reply
        messages.append({"role": "assistant", "content": [b.model_dump(exclude_none=True) for b in resp.content]})
        results = []
        for b in resp.content:
            if b.type == "tool_use":
                out = FUNCS[b.name](**b.input)                 # our code does the math
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": str(out)})
        messages.append({"role": "user", "content": results})
    return "gave up"


rows, score = [], {False: 0, True: 0}
for q, truth in QUESTIONS:
    row = {"question": q, "truth": truth}
    for use_tools in (False, True):
        ans = run(q, use_tools)
        ok = truth in ans
        score[use_tools] += ok
        row["with_tool" if use_tools else "no_tool"] = f"{ans} {'OK' if ok else 'WRONG'}"
    rows.append(row)
    print(f"\n{q}\n  truth: {truth} | no tool: {row['no_tool']} | with tool: {row['with_tool']}")

print(f"\nCorrect without tool: {score[False]}/{len(QUESTIONS)}")
print(f"Correct with tool:    {score[True]}/{len(QUESTIONS)}")
(OUT / "date_results.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
