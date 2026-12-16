# Day 51: What an agent is

Focus: dynamic systems that reason and act. Phase 8 starts.

## Workflow vs agent

| | Workflow | Agent |
|---|---|---|
| Who decides the path? | My code (fixed steps) | The model, step by step |
| Predictable | Yes | Less |
| Cost and latency | Lower | Higher |
| Use when | The steps are known in advance | The steps can't be known in advance |

A workflow is a train on fixed tracks; an agent is a taxi driver choosing the route. **Start with the simplest thing:** single prompt → workflow → agent. Most tasks are not agents.

## Task 1: The 6 patterns, one line each

| # | Pattern | Definition | Example |
|---|---|---|---|
| 1 | **Prompt chaining** | Each step's output is the next step's input, with optional checks between steps | Draft email → translate → tone check |
| 2 | **Routing** | Classify the input, then send it to a specialised path | Easy question → Haiku, hard → Sonnet |
| 3 | **Parallelisation** | Run several LLM calls at once (split the work, or vote) and combine | 3 reviewers on one code change, majority vote |
| 4 | **Orchestrator-workers** | One LLM splits a task it can't plan in advance, workers do the parts, it combines them | "Write a report": one worker per section |
| 5 | **Evaluator-optimiser** | One LLM generates, another critiques, loop until good enough | Translation → critic → revision |
| 6 | **Agent** | The model runs in a loop, choosing tools from feedback until the task is done or a budget runs out | Day 47 date agent: `get_today` → `business_days_between` |

1 to 5 are **workflows** (my code owns the control flow); 6 is the **agent**.

## Task 2: 5 tasks from my job (RVO Steel), classified

My automation tool covers quote → review → order → production → shipping.

| Task | Choice | Why |
|---|---|---|
| Pull the details of a quote request out of a customer email | **Single prompt** | One input, one structured output (Day 32) |
| Check an MTR against the spec | **Workflow** (extract → rule check in code) | Fixed steps; numeric limits are checked by code, not the LLM |
| Build a quote (material + cutting + price) | **Workflow** (prompt chaining) | Price list and rules are fixed |
| Find out why an order is running late (orders, production, mill data) | **Agent** | Where to look isn't known in advance; it may need several systems in a different order each time |
| Answer customer questions (order status, documents) | **Routing** + tools | Classify the question, send it to the right system |

**1 of 5 is an agent.** The rest have known steps, so a workflow is cheaper, faster and easier to test.

## Task 3: The ReAct loop and where it fails

ReAct = **Reason + Act**.

```
Question
  ↓
Thought:      "I need today's date"
  ↓
Action:       get_today()
  ↓
Observation:  "2026-12-16"                 ⚠ ③ tool error swallowed
  ↓
Thought:      "Now count business days"
  ↓
Action:       business_days_between(...)   ⚠ ② same action repeated forever
  ↓
Observation:  "32"
  ↓
Final answer: 32                            ⚠ ① no stop condition: the loop never ends
```

| # | Failure point | Fix |
|---|---|---|
| ① | No stop condition | Step budget (e.g. 5); stop and report when it runs out |
| ② | Repeated action | Remember previous calls; block an identical repeat |
| ③ | Tool error swallowed | Return the error to the model as the observation (`is_error`), so it can fix its call |

## Task 4: What an agent needs that a chain doesn't

| # | Need | My Day 32 date agent |
|---|---|---|
| 1 | **Tool registry** | ✅ `FUNCS` dict |
| 2 | **Loop with a budget** | ✅ `for _ in range(6)` |
| 3 | **State between steps** | ✅ the `messages` list |
| 4 | **Error recovery** | ❌ **Missing:** a tool exception crashes the whole run. Fixed on Day 52 |
