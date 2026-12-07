# Day 33: Chain-of-thought

Focus: make outputs reliable. Code: [`labs/d33-cot`](../labs/d33-cot) (Claude Haiku 5.5).

## Task 1: With and without a step-by-step scaffold

10 multi-step invoice problems (subtotal → discount → 8.25% tax → minus a partial payment), checked against Python `Decimal`. Built-in thinking is **off** for A and B, so the only difference is the prompt.

| Mode | Exact to the cent | Output tokens |
|---|---|---|
| A: answer only (thinking off) | 9/10 (run 1: 8/10) | 1,658 |
| B: show each calculation (thinking off) | 8/10 | 2,791 |
| **C: built-in thinking on, answer only** | **10/10** (both runs) | 2,214 |

[`cot_results.json`](../labs/d33-cot/cot_results.json)

### Honest reading

- **The written step-by-step scaffold didn't help this model** (8/10 vs 9/10). Its misses were 1-cent rounding slips (334.00 vs 333.99, 170.87 vs 170.86).
- **Built-in thinking was the only mode perfect in both runs.** On current models, "think step by step" is mostly replaced by the model's own thinking, controlled by `effort`.
- **10 examples are noisy:** mode A scored 8/10 in run 1 and 9/10 in run 2 with the same prompt. Don't read a 1-point gap as a real difference.
- **My first checker allowed ±1 cent** and showed everything as 10/10. For invoices a cent matters, so the checker is now exact. Same lesson as Day 32: check the checker.

### The refusal I hit

Version 1 of mode B said *"Think step by step inside `<reasoning>` tags"*. Every call came back with `stop_reason: "refusal"` and **0 output tokens**. The API has a `reasoning_extraction` refusal category: prompts that ask the model to write its thinking or reasoning into the output (a `<thinking>` / `<reasoning>` / scratchpad section, a `reasoning` JSON field, "show your full reasoning") are declined. There's no fallback model for it; **change the prompt**.

| Refused ❌ | Allowed ✅ |
|---|---|
| "Think step by step inside `<reasoning>` tags" | "Show the calculation for each step" |
| A `reasoning` field in JSON | A short explanation or the evidence behind the answer |
| "Write out your full reasoning" | `thinking: {"type": "adaptive", "display": "summarized"}`, then read the thinking blocks |

## Task 2: Hidden reasoning, clean answer (RVO Steel MTR check)

[`mtr_check.py`](../labs/d33-cot/mtr_check.py): check a mill test report against ASTM A240 Type 304 limits. The reasoning stays in the model's **summarized thinking blocks**, saved to [`mtr_log.json`](../labs/d33-cot/mtr_log.json) for audit and never shown. The user sees only the `<answer>`.

| Heat | Shown to the user | Correct? |
|---|---|---|
| 7H3381 | PASS | ✅ |
| 9K1204 | FAIL: Cr 17.32 (limit 17.5-19.5) | ✅ chromium below the minimum |
| 2B5570 | FAIL: C 0.071 (limit 0.07), Ni 10.62 (limit 10.5) | ✅ caught a 0.001 overshoot |

Hidden reasoning (from the log, 2B5570): *"carbon at 0.071 is over 0.07 so it fails, nickel at 10.62 is over 10.5 so it fails, and the rest are within range."*

This is a real check from my job. A deterministic rule (`value <= max`) would still be the production choice for numeric limits (Day 11 note); the model helps when MTRs arrive as messy PDFs or scans.

## Refusals and fallback, in one page

### `stop_reason`: why the model stopped

| Value | Meaning | What to do |
|---|---|---|
| `end_turn` | Finished normally | Use the answer |
| `max_tokens` | Ran out of room (Day 32 bug) | Raise `max_tokens` |
| `tool_use` | Wants a tool run | Run it, send `tool_result` |
| **`refusal`** | A safety classifier declined the request | Read `stop_details` |

### Refusal

Like a bank security guard: some requests are stopped before they reach the cashier. Signs: `stop_reason: "refusal"`, empty `content`, often 0 output tokens, and `stop_details` with the category and an explanation.

### Fallback

Retrying a refused request on a **different model**. Not always the answer:

| Case | Action |
|---|---|
| Categories with a recommended fallback | Retry on the fallback model |
| Claude Haiku 5.5 | No server-side fallback: write the retry in your own code (client-side) |
| **`reasoning_extraction`** (my case) | **No fallback.** The problem is the prompt, so change the prompt |

### Handling it in code

```python
if resp.stop_reason == "refusal":
    log(resp.stop_details)      # reasoning_extraction → fix the prompt; others → maybe fallback
elif resp.stop_reason == "max_tokens":
    ...                         # truncated: raise max_tokens
else:
    answer = resp.content[0].text
```

**Never score an empty reply as a wrong answer.** Check `stop_reason` first.
