# Day 36: LLM cost basics + consolidation

## Cost (already familiar, kept short)

- Cost per request = (input tokens × input price + output tokens × output price) / 1M. Haiku 5.5: $0.10 / $0.50 per MTok (Day 30).
- Watch **mean and p95** cost per request; budgets break on the expensive tail.
- Levers prepared in [`labs/d36-cost/measure.py`](../labs/d36-cost/measure.py) (optional, not run): a shorter system prompt ([`system_v4.txt`](../projects/p1-chat-api/prompts/system_v4.txt), 1,015 vs 2,320 characters, same rules) and `effort: "low"` for simple questions, since Haiku 5.5 is already the smallest model and thinking tokens are billed as output.

## Project 1 upgrade → v0.7.0

| Requirement | Done |
|---|---|
| Per-request cost in the response | `cost_usd` on `/chat`, `/chat/structured` and the stream's `done` event; also in the log line ([`pricing.py`](../projects/p1-chat-api/app/core/pricing.py)) |
| One real tool the model can call | `get_current_datetime` on `/chat` ([`tools.py`](../projects/p1-chat-api/app/core/tools.py)); our code runs it, max 3 tool rounds, `tools_used` in the response |
| Structured output on one endpoint | `POST /chat/structured` → validated `{"answer", "details", "knows"}` via `messages.parse` |

Proof: **13/13 tests pass** with the provider mocked (tool loop, structured endpoint, cost math). A live check against real Claude (`/docs`: "What's today's date?" should list `get_current_datetime` in `tools_used`) is still to do.

## Phase 5 checkpoint: LLM concepts

| Concept | Day | Status |
|---|---|---|
| Tokens | 25, 30 | solid |
| Context window | 25, 30 | solid |
| Temperature | 30 | solid (removed from the current Claude API) |
| top_p | 30 | solid (removed from the current Claude API) |
| System prompt | 31 | solid |
| Few-shot | 33 | solid |
| Chain-of-thought | 33 | solid (built-in thinking; `<reasoning>` tags get refused) |
| Structured output | 32 | solid |
| Tool calling | 32 | solid |
| Hallucination | 34 | solid |

Review all 10 from `notes/revision.md` before starting Project 2.
