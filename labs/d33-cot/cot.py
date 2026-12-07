"""Task 1: chain-of-thought on 10 multi-step invoice problems.

Built-in thinking is turned OFF for A and B, so the only difference is the prompt.
  A: answer only          B: show the calculation for each step, then <answer>
  (v1 of B asked for a <reasoning> section: the API refuses that as "reasoning_extraction")
  C: reference: built-in thinking on, answer only
    python labs/d33-cot/cot.py
"""
import json
import re
from decimal import ROUND_HALF_UP, Decimal

from client import MODEL, OUT, client

CASES = []
for i in range(10):
    n1, p1 = 3 + i, Decimal("17.35") + 3 * i
    n2, p2 = 2 + i % 4, Decimal("129.90") - 7 * i
    disc, tax, paid = 5 + i % 4 * 5, Decimal("8.25"), 150 + 25 * i
    q = (f"An invoice has {n1} items at ${p1} and {n2} items at ${p2}. A {disc}% discount applies to the "
         f"subtotal, then {tax}% sales tax is added to the discounted amount. The customer already paid "
         f"${paid}. How much is still owed, rounded to the cent?")
    sub = n1 * p1 + n2 * p2
    owed = sub * (1 - Decimal(disc) / 100) * (1 + tax / 100) - paid
    CASES.append((q, owed.quantize(Decimal("0.01"), ROUND_HALF_UP)))

PROMPTS = {
    "A_answer_only": "Reply with only the final dollar amount, like 123.45. No other text.",
    "B_step_by_step": ("Show the calculation for each step: subtotal, discount, tax, then the amount owed. "
                       "Then give only the final dollar amount inside <answer> tags, like <answer>123.45</answer>."),
    "C_builtin_thinking": "Reply with only the final dollar amount, like 123.45. No other text.",
}


def ask(mode: str, question: str) -> tuple[str, int]:
    extra = {} if mode.startswith("C") else {"thinking": {"type": "disabled"}}
    resp = client.messages.create(model=MODEL, max_tokens=4000, system=PROMPTS[mode],
                                  messages=[{"role": "user", "content": question}], **extra)
    text = "".join(b.text for b in resp.content if b.type == "text")
    if resp.stop_reason == "refusal":                      # never let a refusal look like a wrong answer
        print(f"  REFUSED ({mode}): {resp.stop_details}")
    return text, resp.usage.output_tokens


def final_number(text: str) -> Decimal | None:
    m = re.search(r"<answer>(.*?)</answer>", text, re.S)
    part = m.group(1) if m else text
    nums = re.findall(r"-?\d[\d,]*\.?\d*", part)
    return Decimal(nums[-1].replace(",", "")) if nums else None


rows, score, tokens = [], {m: 0 for m in PROMPTS}, {m: 0 for m in PROMPTS}
for q, truth in CASES:
    row = {"question": q, "truth": str(truth)}
    for mode in PROMPTS:
        text, used = ask(mode, q)
        got = final_number(text)
        ok = got == truth                                  # exact to the cent: invoices can't be off by 1c
        score[mode] += ok
        tokens[mode] += used
        row[mode] = {"got": str(got), "ok": ok, "output_tokens": used}
    rows.append(row)

print(f"{'Mode':<22}{'Accuracy':>10}{'Output tokens':>15}")
for mode in PROMPTS:
    print(f"{mode:<22}{score[mode]:>7}/10{tokens[mode]:>15,}")
(OUT / "cot_results.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
print("Saved cot_results.json")
