# Day 32: Structured output & tool calling

Focus: how LLMs plug into real software. Code: [`labs/d32-tools`](../labs/d32-tools) (reuses Project 1's `.env` and model, Claude Haiku 5.5).

## Task 1: Force a schema, don't parse prose

Capstone domain (SMB finance): extract invoices into a Pydantic model.

```python
class Invoice(BaseModel):
    vendor: str
    invoice_number: str
    invoice_date: date
    currency: str
    line_items: list[LineItem]
    total: Decimal

resp = client.messages.parse(model=MODEL, max_tokens=600, output_format=Invoice, messages=[...])
inv = resp.parsed_output          # an Invoice object, already validated
```

`messages.parse()` sends the schema as `output_config.format` (constrained decoding), so the reply always matches it.

**20 fictional invoices in 4 different styles** (labelled, `key=value;`, chatty email, day/month vs month/day dates; USD, EUR, INR): [`extract.py`](../labs/d32-tools/extract.py) · [`extract_results.json`](../labs/d32-tools/extract_results.json)

| Check | Result |
|---|---|
| Parsed into `Invoice` | **20/20, zero failures** |
| Key fields right (vendor, number, date, currency, total) | 19/20 by my first checker → **20/20** after fixing the checker |

The one "miss" was my checker, not the model: the text said *"this is Pinecrest Cleaning Co. Bill no. ..."*, the model returned `"Pinecrest Cleaning Co."`, my answer key had `"Pinecrest Cleaning Co"`. Lesson: eval code can be wrong too; open every failure.

## Task 2: Three ways to get JSON

| Technique | Failure mode |
|---|---|
| Schema described in the prompt | Nothing enforces it: stray text, missing comma, wrong type → parser crashes |
| Prefill the reply with `{` | **Gone on current models:** a request ending with an assistant turn returns HTTP 400 ("does not support assistant message prefill") |
| Tool-based (schema as a tool's `input_schema`) | Works, but it's a trick: you must force the tool call and read JSON out of `tool_use.input` |
| **Structured outputs** (`output_config.format`, `messages.parse`) ✅ | **My choice.** Constrained decoding → always valid. Limit: some JSON Schema features aren't supported |

## Task 3: The tool-calling loop, traced (real payloads)

[`trace_weather.py`](../labs/d32-tools/trace_weather.py) · full trace: [`trace.json`](../labs/d32-tools/trace.json)

**1. user → model** (question + tool list)
```json
{"role": "user", "content": "Should I take a jacket in Houston today?"}
```

**2. model → app** (`stop_reason = "tool_use"`)
```json
[{"type": "tool_use", "id": "toolu_0167t88eBrfm959bA8NQBVyk", "name": "get_weather",
  "input": {"city": "Houston"}, "caller": {"type": "direct"}}]
```

**3. app → model** (our code ran the tool)
```json
{"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_0167t88eBrfm959bA8NQBVyk",
  "content": "{\"city\": \"Houston\", \"temp_f\": 68, \"condition\": \"Partly cloudy\"}"}]}
```

**4. model → user** (`stop_reason = "end_turn"`)
```json
[{"type": "thinking", "thinking": "", "signature": "CAQSzAUK..."},
 {"type": "text", "text": "Probably not. It's 68°F and partly cloudy in Houston, which is mild. A light layer like a sweatshirt or overshirt would be enough..."}]
```

- The model **asks** for the tool; **our code runs it**. That's where control and security live.
- `tool_use_id` links each result to its request.
- The assistant turn (including the thinking block) goes back unchanged in the next request.

## Task 4: A date agent

[`date_agent.py`](../labs/d32-tools/date_agent.py) · [`date_results.json`](../labs/d32-tools/date_results.json). Tools: `business_days_between`, `add_business_days`, `get_today`, `lookup_invoice` (our ledger). 8 questions, each asked without and with tools, checked against Python.

| Question type | Without tools | With tools |
|---|---|---|
| 6 × business-day arithmetic | 6/6 ✅ but **~640 output tokens each** (it thinks it through) | 6/6 ✅, **83 tokens each** |
| "Business days from **today** until 2027-01-29?" | ❌ answered 281 (doesn't know today's date) | ✅ 39 |
| "Due date of invoice **A-1007** in our ledger?" | ❌ "I don't have access to your ledger" | ✅ 2026-09-21 |
| **Total** | **6/8**, 4,776 output tokens | **8/8**, 758 output tokens |

### Bug I hit on the way

First run said "0/6 without tool", but the answers were **empty**. Haiku 5.5 thinks before answering, and `max_tokens=300` ran out during thinking, so no text was left. Fix: `max_tokens=4000`, and an empty reply now prints its `stop_reason` instead of looking like a wrong answer.

### What tools are really for

1. **Facts the model can't know:** today's date, live prices, weather.
2. **Private data:** our ledger, our database.
3. **Actions:** send an email, create an order.
4. Exact math, cheaper: same answers as thinking, with **6× fewer output tokens** here.

Modern models do arithmetic fine when they can think. The tool wins on facts, private data, actions and cost.
