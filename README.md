# AI Engineer Journey — 90 Days

A build-first, 90-day plan to go from Full Stack Engineer (Java/Spring Boot, Python/FastAPI, Next.js) to AI Engineer, from an SE-foundation refresh to a deployed production AI system. Every day's work lands in this repo.

## 90-Day Goal

By **Day 90**, ship **7 projects** that each pass their acceptance bar with real, dated numbers in their README. The last one is a **deployed, production-grade AI system**. Then pass AI Engineer interviews and land an **AI Engineer** role.

## Capstone Domain

**SMB finance & accounting automation.** The capstone is an assistant for a small retail business that answers questions over its invoices and ledger exports, reconciles them, flags mismatches and duplicates, and drafts entries for human approval. All money math is done in SQL, the LLM only explains and suggests, and every action is audit-logged.

Full scope (user, question, corpus, quality bar): [`docs/capstone-brief.md`](docs/capstone-brief.md) *(Day 4 task — to write)*

## The 7 Projects

| # | Project | Day | Folder |
|---|---------|----:|--------|
| 1 | LLM Chat Service ✅ (v0.7.0 on Day 36: cost, tool, structured) | 10 | [`projects/p1-chat-api`](projects/p1-chat-api) |
| 2 | Chat With Your Documents (already on my resume; prototype only) | 44 | [`projects/p2-doc-chat`](projects/p2-doc-chat) |
| 3 | Enterprise Knowledge Assistant (skipped, concepts only) | 46 | |
| 4 | Research Agent | 57 | `projects/p4-research-agent` |
| 5 | Multi-Agent Research & Report | 63 | `projects/p5-multi-agent` |
| 6 | Document Intelligence Platform | 74 | `projects/p6-doc-intelligence` |
| 7 | **Production AI System (Capstone)** | 90 | `projects/p7-capstone` |

A project is done when it passes its "Done when" bar, not when it merely runs.

> 🎯 **Focused plan:** what I keep, cut and skip from Day 16 on, and the resume projects → [`docs/focused-plan.md`](docs/focused-plan.md)

## Repo Layout

```
notes/               dNN-topic.md — daily write-ups
labs/                dNN-topic/ — throwaway code for a day's exercise
projects/            p1-chat-api … p7-capstone — the 7 builds, each with its own README
evals/               rag_testset.jsonl, test_llm.py, baselines.md, injection_tests.md
prompts/             versioned prompts (system_v1.txt, …) — never inline a prompt in code
docs/                stack.md, eval-policy.md, ship-checklist.md, security.md, cost-report.md, capstone-brief.md
docs/architecture/   Mermaid diagrams: current-state, target-state, p5-graph, serving, mcp
```

## Log

> 📚 **Revision notes:** every concept, function and trap so far → [`notes/revision.md`](notes/revision.md)

- **Day 01:** Mapped the book's 10 chapters to topics → [`notes/d01-map.md`](notes/d01-map.md)
- **Day 03:** Scale concepts for LLM endpoints (performance vs scalability, latency vs throughput, CAP, caching, queues) → [`notes/d03-scale.md`](notes/d03-scale.md)
- **Day 04:** Created this repo
- **Day 05:** `LLMClient` with custom error, retries, type hints (mypy --strict clean) and structured JSON logging → [`labs/d05-python/client.py`](labs/d05-python/client.py)
- **Day 07:** Pandas EDA on Telco churn — cleaned `TotalCharges`, churn by segment, hypothesis → [`notes/d07-eda.md`](notes/d07-eda.md)
- **Day 08:** Project 1 started — FastAPI `POST /chat` + `GET /health`, Pydantic request/response contract with validation (bad input → 422), router-based structure → [`projects/p1-chat-api`](projects/p1-chat-api)
- **Day 09:** Async (`gather` ~10× faster), `async def` vs `def` in FastAPI, first real Claude call with `.env` secrets and a versioned system prompt, SSE streaming (`POST /chat/stream`) → [`notes/d09-async.md`](notes/d09-async.md) · [`labs/d09-async`](labs/d09-async)
- **Day 10:** ✅ **Project 1 shipped — LLM Chat Service**: API-key auth (401), structured token/latency logs, defensible system prompt, boring failures (422/429/502/504 JSON errors), 9 pytest tests with the provider mocked, Dockerfile + README → [`projects/p1-chat-api`](projects/p1-chat-api)
- **Day 11:** ML fundamentals — linear regression: feature, label, weight, bias, loss → [`notes/d11-ml.md`](notes/d11-ml.md)
- **Day 12:** Classification metrics — confusion matrix with business costs, accuracy trap, precision vs recall, ROC/AUC (0.996) with threshold 0.315 for recall ≥ 0.95, classification report (macro vs weighted) → [`notes/d12-metrics.md`](notes/d12-metrics.md) · [`labs/d12-classification`](labs/d12-classification)
- **Day 13:** Train / validation / test splits, overfitting, test-set golden rule, 5-fold cross-validation (recall 0.947 ± 0.043), leakage vs Pipeline, feature scaling for gradient descent (20 steps scaled vs never converging raw) → [`notes/d13-splits.md`](notes/d13-splits.md) · [`labs/d13-validation`](labs/d13-validation)
- **Day 14:** Regression on Kaggle house prices: baseline train RMSE $33,918 vs validation $36,840 (small gap, but underfitting); `OverallQual × GrLivArea` cut it to $34,331, while + / − features did nothing; one-hot `Neighborhood` (survives unseen values) → **$31,862** → [`notes/d14-regression.md`](notes/d14-regression.md) · [`labs/d14-regression`](labs/d14-regression)
- **Day 15:** Unsupervised learning: KMeans on churn customers, picked k = 4 from elbow + silhouette; PCA: 15 of 30 components keep 90% of variance; named segments, "new premium, at-risk" churns at 48%; KMeans → embeddings → semantic search → [`notes/d15-unsup.md`](notes/d15-unsup.md) · [`labs/d15-unsup`](labs/d15-unsup)
- **Day 16:** Trees & ensembles on churn: decision tree 0.647 AUC (overfit) vs random forest 0.827 vs HistGradientBoosting 0.835; logistic regression 0.842 (always run a linear baseline); impurity vs permutation importance (`MonthlyCharges` #3 vs #30) → [`notes/d16-trees.md`](notes/d16-trees.md) · [`labs/d16-trees`](labs/d16-trees)
- **Day 18:** ML workflow (7 steps) + churn baselines: majority 0.500 AUC (73.5% accuracy, 0 recall), tenure only 0.759, logistic regression **0.842** = the bar; reproducible one-file `run.py` that saves the model; leakage hunt (leaky `ChurnReason` → AUC 1.000) → [`notes/d18-workflow.md`](notes/d18-workflow.md) · [`labs/d18-e2e`](labs/d18-e2e)
- **Day 19:** Two ML interview answers with numbers (why was this flagged, how do I know it's good); fraud project skipped per the focused plan → [`notes/d19-interview.md`](notes/d19-interview.md)
- **Day 20:** Neural network intuition (focused plan, concepts only): neuron = logistic regression, why activations matter, forward → loss → backprop → step → [`notes/d20-nn.md`](notes/d20-nn.md)
- **Day 25:** Transformer concepts: tokens, attention (Q/K/V), multi-head, why it beat RNNs, next-token prediction, context window → [`notes/d25-transformer.md`](notes/d25-transformer.md)
- **Day 30:** LLM core concepts: temperature / top_p simulated on logits (removed from the current Claude API), generation lifecycle, cost of 10,000 requests = $4.50 on Haiku 5.5 vs $180 on Opus 5.5 → [`notes/d30-settings.md`](notes/d30-settings.md) · [`notes/d30-cost.md`](notes/d30-cost.md) · [`labs/d30-llm`](labs/d30-llm)
- **Day 31:** Prompting: Project 1 upgraded to `system_v2` (XML-delimited user input, tag escaping in code, canary, fixed `ANSWER`/`DETAILS` shape). Real calls: attacks blocked 4/4, consistent shape **0/10 → 10/10** → [`notes/d31-prompts.md`](notes/d31-prompts.md) · [`labs/d31-prompts`](labs/d31-prompts)
- **Day 32:** Structured outputs (20/20 invoices parsed into Pydantic), real 4-message tool-call trace, date agent: 6/8 → **8/8** with tools and 4,776 → 758 output tokens → [`notes/d32-tools.md`](notes/d32-tools.md) · [`labs/d32-tools`](labs/d32-tools)
- **Day 33:** CoT: built-in thinking 10/10 vs written scaffold 8/10; hit and fixed a `reasoning_extraction` refusal; MTR spec check with hidden reasoning 3/3; few-shot 15 → 15 (easy) → **17/20** (edge cases) → [`notes/d33-cot.md`](notes/d33-cot.md) · [`notes/d33-fewshot.md`](notes/d33-fewshot.md) · [`labs/d33-cot`](labs/d33-cot)
- **Day 34:** Hallucinations: 4 failure modes with mitigations; Project 1 → `system_v3` ("I don't know." 3/3 on unknowable questions, evidence quotes 2/2); 5 high-stakes prompts reviewed; why RAG beats fine-tuning for freshness → [`notes/d34-limits.md`](notes/d34-limits.md) · [`labs/d34-limits`](labs/d34-limits)
- **Day 35:** Embeddings (all-MiniLM-L6-v2, 384 dims): paraphrases 0.66 vs unrelated ≤0.16; 256-token truncation proven; NumPy semantic search 6/6; 3 documented failures (exact ID, negation, no-answer) → [`notes/d35-embeddings.md`](notes/d35-embeddings.md) · [`labs/d35-embeddings`](labs/d35-embeddings)
- **Day 36:** Project 1 → v0.7.0: `cost_usd` per request, a real tool (`get_current_datetime`), `POST /chat/structured`; 13/13 tests; Phase 5 checkpoint (10 LLM concepts) → [`notes/d36-cost.md`](notes/d36-cost.md)
- **Day 37:** Phase 6 starts. Embedding models + chunking measured on my own notes (10 Q/A pairs, recall@3): MiniLM 90% vs bge 80% on 500-char chunks, but **bge + 1500/200 overlap = 100%** (winner in code) → [`notes/d37-embeddings.md`](notes/d37-embeddings.md) · [`labs/d37-retrieval`](labs/d37-retrieval)
- **Day 38:** Vector DB: my notes in Qdrant (85 points, payload source/day/heading), filtered search proven, pre-filter 3 results vs post-filter 0; pgvector decision rule → [`notes/d38-vectordb.md`](notes/d38-vectordb.md) · [`labs/d38-vectordb`](labs/d38-vectordb)
- **Day 39:** Project 2 started: hand-built RAG (bge + Qdrant + Claude with `[S1]` citations), explicit context policy, 10-question test set → [`notes/d39-rag.md`](notes/d39-rag.md) · [`projects/p2-doc-chat`](projects/p2-doc-chat)
- **Days 40-46:** Advanced RAG as concepts (hybrid + RRF, reranking, query rewriting, SQL vs graph, Ragas, access control, tracing). Projects 2 and 3 skipped: RAG project already on my resume → [`notes/d40-46-rag-advanced.md`](notes/d40-46-rag-advanced.md)
- **Day 47:** LangChain: Haiku vs Sonnet swapped with one string (5/5 each), structured output both methods 5/5, `create_agent` date agent 2/2 incl. a 2-tool chain; tools + loop 35 lines raw → 18 → [`notes/d47-langchain.md`](notes/d47-langchain.md) · [`labs/d47-langchain`](labs/d47-langchain)
- **Day 51:** Agents: 5 workflow patterns + agent, 5 RVO Steel tasks classified (only 1 is an agent), ReAct loop with 3 failure points, the 4 things an agent needs → [`notes/d51-agents.md`](notes/d51-agents.md)
- **Day 52:** Tool calling, production style: "do not use when" descriptions, Pydantic schemas, validation before execution, guarded loop. From here on: concepts + interview Q&A + design questions first, code only where it earns a number → [`notes/d52-tools.md`](notes/d52-tools.md) · [`labs/d52-tools`](labs/d52-tools)
