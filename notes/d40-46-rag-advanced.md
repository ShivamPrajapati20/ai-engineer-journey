# Days 40 to 46: Advanced RAG (interview summary)

**Decision (2026-12-14):** my resume already has a "Chat With Your Documents" RAG project, so I skipped building Project 2 and Project 3 again and moved on to agents. The hand-built prototype stays in [`projects/p2-doc-chat`](../projects/p2-doc-chat) (hybrid search + reranker + 30-question eval set in [`evals/rag_testset.jsonl`](../evals/rag_testset.jsonl)), unrun. These are the concepts to know and to port into my existing RAG project.

## Retrieval quality levers, in priority order

| # | Lever | What it fixes |
|---|---|---|
| 1 | **Chunking** | Answers split across chunks, text cut by the token limit (Day 37: 80% → 100%) |
| 2 | **Embedding model** | Weak semantic matching; choose with recall@k on your data, together with chunk size (Day 37) |
| 3 | **Hybrid search** | Exact terms vectors miss: IDs, codes, acronyms, names (Day 35: "heat 2B5570" returned 9K1204) |
| 4 | **Reranking** | Right chunk retrieved but ranked too low; negation and near-duplicates |
| 5 | **k / context policy** | Too little context (misses multi-chunk answers) or too much (noise, cost) |

## Hybrid search

- **Dense vectors** = meaning. **Sparse vectors (BM25)** = exact words, weighted by rarity (IDF).
- Run both, then merge the two ranked lists with **Reciprocal Rank Fusion (RRF)**: each document scores `Σ 1 / (60 + rank)` across the lists. It uses ranks, not raw scores, so the two scales don't need to match.
- In Qdrant: two named vectors per point (`dense`, `bm25`), two `Prefetch` queries, `FusionQuery(fusion=RRF)`.

## Reranking: retrieve wide, rerank narrow

- A **bi-encoder** (embedding model) encodes the question and the chunk **separately**: fast, works with an index, less precise.
- A **cross-encoder** (e.g. `ms-marco-MiniLM-L-6-v2`) reads question + chunk **together**: much more precise, too slow to run on the whole corpus.
- Pattern: retrieve **20** with hybrid search → cross-encoder rescores → keep the top **5**. Costs extra latency per query (tens to a few hundred ms on CPU); measure it as p95.

## Advanced retrieval

| Technique | When it helps |
|---|---|
| **Query rewriting** | Turn a messy question into a clean standalone search query |
| **Multi-query** | Generate 3 variants, retrieve for each, fuse (RRF); helps vague questions |
| **Conversational rewrite** | "What about the second one?" → rewrite with chat history before retrieval |
| **SQL retrieval** beats vectors | Aggregates and exact filters: "How many orders shipped late in March?", "total invoiced to customer X" |
| **Graph retrieval** beats vectors | Multi-hop relations: "Which customers bought plate from heats that failed MTR checks?" |

## RAG evaluation (Ragas)

| Metric | Measures | Half |
|---|---|---|
| **Context recall** | Did retrieval bring the facts needed? | Retrieval |
| **Context precision** | Are the retrieved chunks relevant (little noise)? | Retrieval |
| **Faithfulness** | Is every claim in the answer supported by the context? | Generation |
| **Answer / factual correctness** | Does the answer match the ground truth? | Generation |

- **Diagnose by half:** low context recall → fix retrieval (chunking, hybrid, k). High recall but low faithfulness → fix generation (prompt, citations, model).
- **Test set types:** single-chunk, multi-chunk, numerical, out-of-scope (must get "I don't know"), ambiguous. Score by type.
- **Refusal gate:** if the top reranked score is below a threshold tuned on the eval set, answer "I could not find this in your documents" without calling the LLM.
- **Release gate:** re-run the eval harness before every merge; a refactor that moves a metric is a bug.

## Enterprise RAG (Project 3 ideas)

- **Access control:** store `department` / `access_tags` in the payload and **pre-filter** every query by the user's permissions, so a chunk the user can't see is never retrieved (and never reaches the LLM).
- **Observability (Langfuse):** one trace per request with the query, rewritten query, retrieved chunk ids and scores, reranked set, final prompt, model, tokens, latency, cost. Answers: most-retrieved document, p95 latency, mean cost per answer, slowest step.

## 🎯 Interview points

| Question | Answer |
|---|---|
| Why hybrid search? | Dense vectors miss exact tokens (IDs, codes, names); BM25 catches them. RRF merges both rankings by rank, so score scales don't matter. |
| Bi-encoder vs cross-encoder? | Bi-encoder embeds separately (fast, indexable); cross-encoder reads the pair together (accurate, slow). Retrieve wide with the first, rerank narrow with the second. |
| How do you evaluate RAG? | A labelled test set by question type; retrieval metrics (context recall/precision) and generation metrics (faithfulness, correctness), e.g. with Ragas; tag each failure as retrieval or generation. |
| When is vector search the wrong tool? | Aggregates and exact filters (SQL) and multi-hop relationships (graph). |
| How do you enforce document permissions in RAG? | Access tags in metadata and a mandatory pre-filter on every query, so unauthorized chunks are never retrieved. |
