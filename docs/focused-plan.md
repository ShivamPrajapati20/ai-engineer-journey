# Focused Plan (Days 16 to 90)

Decided on 2026-11-28. I work a 7 to 7 job, so every day has to pay off.

## The filter

Keep a topic only if at least one answer is "yes":

1. Is it used every day in industry?
2. Is it asked in AI Engineer interviews?
3. Does it produce a project for my resume?

Result: about **50 study days instead of 75**, with nothing important dropped.

## Keep, cut, skip

| Topic | Days | Decision | Why |
|---|---|---|---|
| ML wrap-up | 16, 18, 19 | ✅ Keep, compressed | Interview basics + one classic ML project |
| Gradient descent | 17 | ⏭️ Skip | Covered on Day 13 |
| Neural nets, CNN, RNN, GPT from scratch, HF, NLP project | 20 to 29 | ✂️ **2 days, concepts only** | Interviews ask about transformers, attention, tokens; AI Engineers rarely build CNNs |
| LLM core, prompting, tool calling, embeddings, cost | 30 to 36 | ✅ Keep | Core of every AI Engineer interview |
| **RAG** + Projects 2 and 3 | 37 to 46 (skip 40) | ✅✅ Keep | Most AI Engineer jobs are RAG work |
| Frameworks: LlamaIndex deep-dive, DSPy, Semantic Kernel | 40, 48 to 50 | ⏭️ Skip | LangChain + LangGraph are enough |
| LangChain fundamentals | 47 | ✅ Keep (1 day) | Most common framework in job posts |
| **Agents** + Project 4 | 51 to 57 | ✅ Keep | The hottest topic right now |
| LangGraph + Project 5 | 58 to 60, 63 | ✅ Keep | Skip CrewAI / AutoGen (61, 62) |
| **Evals, tracing, guardrails, CI** | 64 to 69 | ✅✅ Keep all | Asked most in senior interviews |
| **Document AI** + Project 6 | 70 to 74 | ✅✅ Keep | Directly tied to MTR / PDF work at RVO Steel |
| Context engineering, MCP | 75 to 77 | ✅ Keep | New and in demand |
| Fine-tuning, LoRA, local models | 78 to 82 | ✂️ 2 days | "When to fine-tune" is asked; daily work is rare |
| Serving, quantization, Kubernetes | 83 to 85 | ✂️ 1 day, concepts | |
| Security, cost, system design | 86 to 89 | ✅ Keep | Interview rounds |
| Capstone | 90 | ✅ Keep | Final resume project, deployed |

Paid courses (Andrew Ng on Coursera) are skipped; concepts are taught in the session instead.

## Resume projects

| # | Project | Shows |
|---|---|---|
| 1 | LLM Chat Service ✅ | FastAPI, SSE streaming, auth, error handling, tests, Docker |
| 2 | **Churn Risk API** (Day 19) | Gradient boosting, evaluation, served with FastAPI + Docker |
| 3 | **Enterprise RAG Assistant** (Projects 2 + 3) | Hybrid search, reranking, citations, metadata filters, evals |
| 4 | **Research Agent** (Projects 4 + 5) | Tool calling, agents, LangGraph, tracing |
| 5 | **Document Intelligence** (Project 6) | PDF parsing, structured extraction (MTRs), validation |
| 6 | **Capstone** (Project 7) | Everything together, deployed with a live URL |

Every project README reports real numbers (AUC, latency, accuracy, cost).

## Day 16 under this plan

- ✅ Task 1: tree vs forest vs boosting (done)
- Task 2: why trees beat linear models on tabular data
- Task 3: feature importance vs permutation importance
- ⏭️ Task 4: Andrew Ng Course 2 (paid), skipped
