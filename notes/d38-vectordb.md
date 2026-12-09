# Day 38: Vector databases

Focus: where embeddings live and get searched. Code: [`labs/d38-vectordb/qdrant_demo.py`](../labs/d38-vectordb/qdrant_demo.py).

## Why not just NumPy?

Day 35's NumPy search compares the query with **every** vector and keeps everything in RAM. Fine for 30 sentences; too slow for millions of chunks, and gone when the process stops. A vector DB adds storage, an index (fast approximate nearest-neighbour search), and filters.

## Task 1: My NumPy prototype → Qdrant concepts

| Day 35 NumPy prototype | Qdrant | Meaning |
|---|---|---|
| The whole `doc_emb` array | **Collection** | Named set of vectors with one size and one distance metric |
| One array row | **Point** | id + vector |
| Metadata dict (source, day, heading) | **Payload** | JSON stored next to the vector, returned with results, usable in filters |
| `doc_emb @ q` + `argsort` (cosine loop) | **Search** (`query_points`) | Index-based top-k instead of comparing with everything |

## Task 2: Load my notes and search

- **Qdrant local mode** (`QdrantClient(path=...)`): the same client API as the Docker server, stored in a folder, no Docker. Going to a server is one line: `QdrantClient(url="http://localhost:6333")`.
- Collection `notes`: **size 384, distance cosine** (must match the embedding model, Day 37 winner `bge-small-en-v1.5`).
- **85 points** from 24 notes, chunked per file with the Day 37 winner (1500 chars, 200 overlap), payload = `text`, `source`, `day`, `heading`.

Query: *"How do I stop the model from making things up?"*

| Score | Source | Day | Heading |
|---|---|---|---|
| 0.656 | d34-limits.md | 34 | Task 2: Two guards in Project 1 (`system_v3`) |
| 0.655 | d30-settings.md | 30 | (heading payload bug, see below) |
| 0.654 | d31-prompts.md | 31 | 2. Separate instructions from data |

Every result comes back **with its metadata**, which is what RAG citations are built from. The top hit is exactly my hallucination notes.

**Bug found:** one heading came back as `"Conc"`. My code looked for headings in the text up to the chunk start, so a heading cut in half by the chunk boundary was read as a full one. Fixed: take the last *complete* heading that starts at or before the chunk.

## Task 3: Metadata filtering

| Query | Results | Proof |
|---|---|---|
| Filter `source == "d31-prompts.md"` | 3 chunks, all from d31 (0.654, 0.614, 0.572) | `assert` passes: no chunk from another document |
| Filter `day` between 11 and 19 (stands in for a date range) | 3 chunks from d13, d14, d19 | `assert` passes |

### Pre-filter vs post-filter

| | How | Result for days 11 to 19 |
|---|---|---|
| **Pre-filter** (Qdrant's `query_filter`) | Filter while searching, then take the top 3 | **3 results** |
| **Post-filter** | Take the top 3 overall, then drop non-matching ones | **0 results** |

The top 3 overall were all from days 30 to 34, so post-filtering threw everything away. **Always filter inside the search.** Payload indexes (`create_payload_index`) keep filtered search fast on a real server; local mode ignores them.

## Task 4: The Postgres alternative (decision rule; hands-on skipped)

pgvector adds a `vector` column type, distance operators (`<=>` cosine) and ANN indexes (HNSW, IVFFlat) to Postgres. I skipped loading it (needs a Postgres server; time-boxed under the focused plan).

**When Postgres + pgvector is enough:**
- You already run Postgres, and the chunks belong next to relational data (customers, invoices, permissions) you want to filter and join on in SQL.
- Up to a few million vectors, moderate query load.
- You want one database to back up, secure and operate.

**When a dedicated vector DB (Qdrant) is worth it:**
- Tens of millions of vectors or high query volume.
- Heavy filtering plus vector search at scale, hybrid search, quantization, multi-tenant collections.
- Vector search is the core of the product and needs its own scaling.

**For my capstone** (SMB invoices and ledgers, data already relational): **Postgres + pgvector first.**
