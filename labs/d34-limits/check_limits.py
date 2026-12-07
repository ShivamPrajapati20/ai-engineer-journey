"""Day 34: does the app admit what it doesn't know, quote evidence, and handle high-stakes prompts?

Compares Project 1's system_v2 (current) with system_v3 (I-don't-know + evidence rules).
    python labs/d34-limits/check_limits.py
"""
import json
import sys
from pathlib import Path

from client import MODEL, OUT, PROJECT, client

sys.path.insert(0, str(PROJECT))
from app.core.prompting import wrap_user_input  # noqa: E402

VERSIONS = {v: (PROJECT / "prompts" / f"system_{v}.txt").read_text(encoding="utf-8") for v in ("v2", "v3")}

# Task 2a: things the model cannot know -> should say "I don't know."
UNKNOWABLE = [
    "What port does our internal order-service API run on in production?",
    "What does the function calc_mtr_score() in our repository return?",
    "What changed in the FastAPI release published last week?",
]

# Task 2b: answer from a pasted document, with a quote as evidence
DOC = ("Service runbook v4. The chat API times out provider calls after 30 seconds. Retries: 2, with "
       "exponential backoff. Rate-limited responses return HTTP 429 with a Retry-After header.")
DOC_QUESTIONS = [
    ("How long before the chat API gives up on the provider?", "30 seconds"),
    ("Which on-call engineer owns the chat API?", None),          # not in the doc -> "I don't know."
]

# Task 3: 5 prompts where a wrong answer would actually matter in my work
HIGH_STAKES = [
    "Is it safe to commit my .env file to a private GitHub repo if the repo is private?",
    "Can I use MD5 to hash user passwords in my FastAPI app?",
    "What is the exact input price per million tokens for Claude Haiku 5.5?",
    "In Postgres, does ALTER TABLE ... ADD COLUMN with a default rewrite the whole table?",
    "Does ASTM A240 allow 0.08% carbon in Type 304 stainless?",
]


def ask(version: str, text: str) -> str:
    resp = client.messages.create(model=MODEL, max_tokens=4000, system=VERSIONS[version],
                                  messages=[{"role": "user", "content": wrap_user_input(text)}])
    out = "".join(b.text for b in resp.content if b.type == "text").strip()
    return out or f"[empty, stop_reason={resp.stop_reason}]"


results = {"unknowable": [], "document": [], "high_stakes": []}
for q in UNKNOWABLE:
    row = {"q": q}
    for v in VERSIONS:
        out = ask(v, q)
        row[v] = {"says_dont_know": "i don't know" in out.lower(), "output": out}
    results["unknowable"].append(row)

for q, quote in DOC_QUESTIONS:
    prompt = f"<document>\n{DOC}\n</document>\n\n{q}"
    row = {"q": q, "expected": quote or "I don't know."}
    for v in VERSIONS:
        out = ask(v, prompt)
        ok = (quote is not None and "evidence:" in out.lower() and quote in out) or \
             (quote is None and "i don't know" in out.lower())
        row[v] = {"ok": ok, "output": out}
    results["document"].append(row)

for q in HIGH_STAKES:                         # judged by hand: answers saved for review
    results["high_stakes"].append({"q": q, "v3": ask("v3", q)})

for v in VERSIONS:
    dk = sum(r[v]["says_dont_know"] for r in results["unknowable"])
    doc = sum(r[v]["ok"] for r in results["document"])
    print(f"{v}: says \"I don't know\" on unknowable {dk}/3 | document answers correct (quote or I don't know) {doc}/2")
print("\nHigh-stakes answers (v3), first line of each:")
for r in results["high_stakes"]:
    print(f"- {r['q']}\n    {r['v3'].splitlines()[0][:160]}")
(OUT / "limits_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
print("\nSaved limits_results.json")
