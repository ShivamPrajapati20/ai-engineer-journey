# Day 52: Tool calling, production style

Code (optional to run): [`labs/d52-tools`](../labs/d52-tools): Pydantic-generated schemas, validated dispatch, a guarded loop, and a retriever-as-a-tool cost test. Tested offline with a fake model.

## Concepts

### 1. A tool description must say when NOT to use it

The model only sees the name, description and schema. Without a "do not use when" clause it over-uses tools (searches for "say hello in Spanish") and picks the wrong one.

| Tool | Do NOT use when |
|---|---|
| `search_documents(query, top_k, source_filter)` | General knowledge, arithmetic, greetings, anything about sales orders |
| `get_record(id)` | No exact order id; searching or listing orders |

### 2. Schemas come from Pydantic, not hand-written JSON

```python
class GetRecordArgs(BaseModel):
    id: str = Field(pattern=r"^SO-\d{4}$", description="Sales order id, format SO-1234")

tool = {"name": "get_record", "description": "...", "input_schema": GetRecordArgs.model_json_schema()}
```

One source of truth: the schema can't drift from the code that uses it.

### 3. Validate arguments BEFORE executing

The model's arguments are **untrusted input**, like a form a user submits.

| Model sent | Result |
|---|---|
| `get_record(id="1042")` | Rejected: `id: String should match pattern '^SO-\d{4}$'. Fix them and call again.` Not executed |
| `search_documents(top_k=50)` | Rejected: `top_k: Input should be less than or equal to 10` |
| `get_record(id="SO-9999")` | Valid, but the tool fails → `KeyError: No sales order SO-9999` returned as the observation, no crash |

Errors go back to the model as `tool_result` with `is_error: true`, so it can correct itself.

### 4. A guarded loop (fixes Day 51's three failure points)

| Guard | Implementation |
|---|---|
| Step budget | Stop after 5 steps with "budget used up" instead of looping forever |
| Repeat guard | An identical call (same tool + same arguments) is refused with a message |
| Error recovery | Validation errors and tool exceptions become observations; the loop never raises |

### 5. Retriever as a tool

Instead of always retrieving, give the model `search_documents` and let it decide. "17 × 23" or "What does HTTP 404 mean?" need no search, so the model skips it and the context (and cost) shrinks. Trade-off: the model can also skip a search it needed, so test both kinds of questions.

## 🎯 Interview questions

| Question | Answer |
|---|---|
| How do you write a good tool definition? | Clear name, precise typed schema with constraints, and a description that says when to use it **and when not to**. |
| Do you trust the model's tool arguments? | No. Validate them against a schema (e.g. Pydantic) before executing, and return clear errors so the model can retry. |
| What happens when a tool fails? | Catch it and return the error as the tool result (`is_error`), never crash the loop; the model can fix the call or explain. |
| How do you stop an agent from running forever? | Step budget, repeat guard, plus time and cost limits; return a clear "stopped" result. |
| Always retrieve or let the model decide? | Always-retrieve is predictable but wastes tokens on questions that don't need it. Retrieval-as-a-tool saves cost but can skip needed searches; evaluate both on mixed questions. |

## 🏗️ Design question

> **An internal assistant for RVO Steel staff can look up orders, check inventory, and email customers. How do you design its tools so it can't do damage?**

Things to cover: read vs write tools, which tools need human approval, argument validation, permissions per user, limits, and audit logs.
