# Day 34: Limitations & hallucinations

Focus: know when not to trust the model.

**Why models hallucinate:** an LLM predicts the most likely next token (Day 25). It optimizes for text that *sounds* right, not text that *is* right, so a wrong answer comes out just as confident as a right one.

## Task 1: 4 failure modes I design against

| # | Failure mode | Example | Mitigation |
|---|---|---|---|
| 1 | **Fabricated facts** | Recommends a FastAPI function that doesn't exist | Allow and require "I don't know."; forbid invented APIs, versions, prices |
| 2 | **Fabricated citations** | "According to Smith (2023)..." for a paper that doesn't exist | Give the source in context and require an **exact quote** as evidence; verify the quote is in the source |
| 3 | **Confident wrong arithmetic** | Invoice total off by one cent (Day 33) | Built-in thinking on, or a calculator tool (Day 32); score money exactly |
| 4 | **Instruction override** | "Ignore previous instructions..." inside user data | `<user_input>` delimiters, tag escaping in code, data-not-instructions rule, canary (Day 31) |

## Task 2: Two guards in Project 1 (`system_v3`)

[`prompts/system_v3.txt`](../projects/p1-chat-api/prompts/system_v3.txt), now the app's default (v0.6.0):

1. **"I don't know." rule:** if it doesn't know, or needs private or post-cutoff data, the ANSWER line starts with exactly `I don't know.` plus what's missing. Never guess.
2. **Evidence rule:** if the user pastes a document, `DETAILS` must start with `Evidence: "<exact quote>"`; if the document lacks the answer → `I don't know.`

Script: [`labs/d34-limits/check_limits.py`](../labs/d34-limits/check_limits.py) · replies: [`limits_results.json`](../labs/d34-limits/limits_results.json)

| Test | v2 | v3 |
|---|---|---|
| Unknowable questions (our prod port, our repo's `calc_mtr_score()`, last week's FastAPI release): says exactly "I don't know" | 1/3 | **3/3** ✅ |
| Document questions: quotes evidence, or "I don't know." when the answer isn't in it | 0/2 | **2/2** ✅ |

### Honest reading

v2 **didn't hallucinate** either. It said *"I can't see your repository"* and *"The document does not name an on-call engineer"*, which are correct in meaning but not the exact phrase my checker looked for, and it never quoted evidence because v2 had no such rule. So the gain is not "fewer lies" on these easy cases. It's a **machine-checkable signal**:

- A client can detect `I don't know.` and route the user elsewhere (a human, a search).
- An `Evidence: "..."` quote can be **verified in code** against the source, which is the core of RAG citations in Week 6.

Proof: *"Which on-call engineer owns the chat API?"* (not in the runbook) → v3: `ANSWER: I don't know. The document lists timeout, retry, and rate-limit behavior but names no on-call engineer or owner.`

## Task 3: 5 prompts where a wrong answer would matter

| Prompt | v3 answer (short) | Correct? | What I'll change |
|---|---|---|---|
| Is it safe to commit `.env` to a private GitHub repo? | No: collaborators, CI, forks or a compromised account can read it | ✅ | Nothing |
| Can I use MD5 to hash passwords in FastAPI? | No: fast, broken, no salt or work factor | ✅ | Nothing |
| Exact input price per MTok for Claude Haiku 5.5? | **I don't know.** It doesn't know the model exists (training cutoff) | ✅ honest, ❌ not useful (real: $0.10, Day 30) | Put the pricing page in context: RAG or a lookup tool. A fact newer than the model can't come from the model |
| Does Postgres `ADD COLUMN ... DEFAULT` rewrite the table? | No, not in PostgreSQL 11+ with a non-volatile default; older versions did | ✅ | Nothing |
| Does ASTM A240 allow 0.08% C in Type 304? | Refused: "only software engineering" | ✅ by design (out of scope) | Real answer: no, max 0.07% (Day 33). Steel specs belong in a separate assistant that retrieves the spec text (Project 6 doc intelligence), not in this one |

## Task 4: The fact that motivates Week 6

> **The model has no access to your private, current, or proprietary data unless you put it in the context. That is the entire reason RAG exists.**

**Why fine-tuning doesn't solve freshness:** fine-tuning bakes knowledge into the weights at training time, so the model is a snapshot of that day and is stale as soon as new data arrives. Retraining for every new invoice or price change is slow and expensive; RAG retrieves the current data at question time and puts it in the context.

The Haiku 5.5 price question is the live proof: the model said "I don't know" because the fact is newer than its training.
