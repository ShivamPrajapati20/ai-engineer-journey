"""Tasks 3 + 4: zero-shot vs few-shot on 20 ledger lines, and easy vs edge-case examples.

Our bookkeeping has house rules a model can't guess (e.g. cloud hosting is booked as Utilities).
    python labs/d33-cot/fewshot.py
"""
import json
from typing import Literal

from pydantic import BaseModel

from client import MODEL, OUT, client

Label = Literal["Office Supplies", "Software", "Travel", "Meals", "Utilities", "Professional Services"]


class Category(BaseModel):
    category: Label


RULES = ("Classify each ledger line into one category: Office Supplies, Software, Travel, Meals, "
         "Utilities, Professional Services.")

EASY = [("Staples - printer paper, 10 reams", "Office Supplies"),
        ("Delta Air Lines - HOU to DAL round trip", "Travel"),
        ("Microsoft 365 Business annual licence", "Software")]
EDGE = [("AWS monthly bill - EC2 and S3", "Utilities"),                 # house rule: hosting = Utilities
        ("Uber - ride to client site in Katy", "Travel"),              # Uber ride = Travel ...
        ("Uber Eats - lunch during month-end close", "Meals")]         # ... Uber Eats = Meals

TEST = [
    ("Office Depot - toner cartridges", "Office Supplies"),
    ("Slack Pro - 12 seats", "Software"),
    ("Southwest - flight to Austin for audit", "Travel"),
    ("Chipotle - team lunch", "Meals"),
    ("CenterPoint Energy - office electricity", "Utilities"),
    ("Smith & Lee CPA - quarterly tax filing", "Professional Services"),
    ("Google Cloud - Cloud SQL instance", "Utilities"),
    ("Azure monthly - app service hosting", "Utilities"),
    ("DigitalOcean droplets - November", "Utilities"),
    ("Uber - airport to hotel, Dallas", "Travel"),
    ("Uber Eats - dinner for late shipping shift", "Meals"),
    ("Lyft - ride to supplier meeting", "Travel"),
    ("DoorDash - breakfast for inventory count", "Meals"),
    ("Comcast Business - office internet", "Utilities"),
    ("Adobe Acrobat Pro - 3 seats", "Software"),
    ("Amazon - sticky notes and pens", "Office Supplies"),
    ("Vercel Pro - website hosting", "Utilities"),
    ("Legal Zoom - contract review attorney", "Professional Services"),
    ("Hilton - 2 nights, Houston trade show", "Travel"),
    ("Heroku - production dynos", "Utilities"),
]


def shots(examples):
    return "".join(f"<example>\n<line>{t}</line>\n<category>{c}</category>\n</example>\n" for t, c in examples)


SETS = {
    "zero-shot": RULES,
    "few-shot: 3 easy": f"{RULES}\n\n<examples>\n{shots(EASY)}</examples>",
    "few-shot: 3 edge cases": f"{RULES}\n\n<examples>\n{shots(EDGE)}</examples>",
}


def classify(system: str, line: str) -> str:
    resp = client.messages.parse(model=MODEL, max_tokens=1000, system=system, output_format=Category,
                                 thinking={"type": "disabled"},
                                 messages=[{"role": "user", "content": f"<line>{line}</line>"}])
    return resp.parsed_output.category


results, misses = {}, {}
for name, system in SETS.items():
    preds = [classify(system, t) for t, _ in TEST]
    results[name] = sum(p == c for p, (_, c) in zip(preds, TEST))
    misses[name] = [f"{t} -> {p} (want {c})" for p, (t, c) in zip(preds, TEST) if p != c]

print(f"{'Prompt':<26}{'Accuracy':>10}")
for name, ok in results.items():
    print(f"{name:<26}{ok:>7}/20")
(OUT / "fewshot_results.json").write_text(json.dumps({"accuracy": results, "misses": misses}, indent=2),
                                          encoding="utf-8")
print("Saved fewshot_results.json (open it to see every miss)")
