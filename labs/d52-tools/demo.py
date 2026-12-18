"""Day 52 Tasks 1, 2 and 4: schemas, both loop exits, and a malformed call caught before execution.

    python labs/d52-tools/demo.py
"""
import json

from loop import run_agent
from tools import TOOLS, dispatch

print("=== Task 1: schemas (generated from Pydantic) ===")
for t in TOOLS:
    print(f"{t['name']}: params {list(t['input_schema']['properties'])} | 'Do NOT use' clause: {'Do NOT use' in t['description']}")

print("\n=== Task 4: malformed calls are rejected before execution ===")
for name, args in [("get_record", {"id": "1042"}),                       # wrong id format
                   ("search_documents", {"query": "rag", "top_k": 50}),  # top_k out of range
                   ("get_record", {"id": "SO-9999"})]:                   # valid format, missing record
    content, is_error = dispatch(name, args)
    print(f"{name}({json.dumps(args)}) -> is_error={is_error}: {content}")

print("\n=== Task 2: success path ===")
r = run_agent("What is the status of sales order SO-1043, and what did my notes say about why orders run late?")
print(f"status={r.status} steps={r.steps} tools={r.tool_calls}\nerrors={r.errors}\nanswer: {r.answer[:300]}")

print("\n=== Task 2: budget-exhausted path (budget = 1 step) ===")
r = run_agent("Look up sales order SO-1042, then search my notes for its product.", max_steps=1)
print(f"status={r.status} steps={r.steps} tools={r.tool_calls}\nanswer: {r.answer}")

print("\n=== Task 4 live: the model sends a bad id, gets the error, fixes it ===")
r = run_agent("Get the record for sales order 1042. Pass the id exactly as I wrote it: 1042.")
print(f"status={r.status} tools={r.tool_calls}\nerrors={r.errors}\nanswer: {r.answer[:200]}")
