# Day 47: LangChain fundamentals

Focus: frameworks, after understanding the internals (Days 30 to 39 were raw SDK). Code: [`labs/d47-langchain`](../labs/d47-langchain). Versions: `langchain` 1.7, `langchain-anthropic` 1.9.

## Task 1: What LangChain adds over raw SDK calls

| # | Feature | What it is | Do I need it? |
|---|---|---|---|
| 1 | **Provider abstraction** | `init_chat_model("anthropic:claude-haiku-5-5")` → swap the string, keep the code | Yes, when comparing or switching models |
| 2 | **Message types** | `HumanMessage`, `AIMessage`, `ToolMessage` shared by every provider | Yes, if I support more than one provider |
| 3 | **Streaming** | The same `.stream()` for every model | Not much: the raw SDK already streams easily (Project 1) |
| 4 | **Middleware** | Hooks around each model / tool call (logging, retries, guardrails, summarizing) | Yes, for production agents |
| 5 | **Tool binding** | `@tool` builds the schema from the type hints + docstring; `create_agent` runs the tool loop | Yes: it removes the most boilerplate |

## Task 2: Same code path, two models, one config change

[`swap_models.py`](../labs/d47-langchain/swap_models.py): 5 factual questions through `init_chat_model(spec).invoke(...)`; the only change is the `spec` string.

| Model | Correct |
|---|---|
| `anthropic:claude-haiku-5-5` | 5/5 |
| `anthropic:claude-sonnet-5-5` | 5/5 |

Identical behaviour on these questions. A different provider is the same one-line change (`"openai:..."`) after installing its package and setting its key; I used a second Claude model because I only have an Anthropic key.

## Task 3: Day 32 rebuilt with LangChain

### Structured output ([`lc_structured.py`](../labs/d47-langchain/lc_structured.py))

```python
extractor = init_chat_model("anthropic:claude-haiku-5-5").with_structured_output(Invoice, method="json_schema")
invoice = extractor.invoke("Extract the invoice ...")
```

| Method | What it sends | Parsed |
|---|---|---|
| `function_calling` (LangChain's default) | The schema as a tool + `tool_choice` forcing that tool | 5/5 |
| `json_schema` | `output_config.format` = native structured outputs (same as Day 32) | 5/5 |

I suspected the default (a forced tool call) might clash with Haiku 5.5's built-in thinking. **It didn't**: both worked. I'd still pick `json_schema`: it's constrained decoding, the same guarantee as Day 32, not a tool-call trick.

### Tool calling ([`lc_agent.py`](../labs/d47-langchain/lc_agent.py))

```python
@tool
def business_days_between(start: str, end: str) -> int:
    """Count Monday-Friday days from start (inclusive) to end (exclusive). Dates are YYYY-MM-DD."""
    return int(np.busday_count(start, end))

agent = create_agent(model="anthropic:claude-haiku-5-5", tools=[business_days_between, get_today], system_prompt="...")
agent.invoke({"messages": [{"role": "user", "content": question}]})
```

| Question | Truth | Answer | Tools the agent chose |
|---|---|---|---|
| Business days 2026-03-02 → 2026-11-17 | 186 | 186 ✅ | `business_days_between` |
| Business days from today → 2027-01-29 | 32 | 32 ✅ | `get_today`, then `business_days_between` |

The second one is a real 2-step chain: the agent first asked for today's date, then used it in the calculation.

### Lines of code (non-comment)

| Part | Raw SDK (Day 32) | LangChain |
|---|---|---|
| Tool schemas (hand-written JSON) | 17 | 0 (built from type hints + docstrings) |
| Agent loop (call → run tools → `tool_result` → repeat) | 18 | 0 (`create_agent`) |
| **Tools + agent total** | **35** | **18** |
| Structured extraction call | 5 | 5 |

### Which I prefer

- **Tools / agents → LangChain.** Half the code, schemas can't drift from the function signature, and the loop is tested by someone else.
- **One-shot calls and structured output → about the same.** The raw SDK is just as short and hides nothing.
- Because I built the raw loop first, I know what `create_agent` does under the hood: `tool_use` → run → `tool_result` with the same id → repeat until `stop_reason` isn't `tool_use`.

## Task 4: Refactor without regressing

Skipped: Project 3 (the pipeline to refactor) was skipped on Day 46. The rule still stands: after any refactor, re-run the eval set; if a score moves, it's a bug, not a refactor.
