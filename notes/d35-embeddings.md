# Day 35: Embeddings, the bridge to RAG

Focus: text as vectors. Model: `sentence-transformers/all-MiniLM-L6-v2`, runs locally, no API cost. Code: [`labs/d35-embeddings`](../labs/d35-embeddings).

## Task 1: 5x5 cosine similarity

[`similarity.py`](../labs/d35-embeddings/similarity.py). Embeddings are normalized, so `emb @ emb.T` is the cosine matrix (Day 6 dot product).

|  | A late plates | B delayed sheets | C python | D biryani | E invoice tax |
|---|---|---|---|---|---|
| **A** "The shipment of steel plates will arrive late." | 1.00 | **0.66** | 0.10 | 0.09 | 0.12 |
| **B** "Our order of steel sheets is going to be delayed." | **0.66** | 1.00 | 0.16 | 0.12 | 0.04 |
| **C** "Python lists are ordered and mutable." | 0.10 | 0.16 | 1.00 | 0.02 | 0.06 |
| **D** "I had biryani for dinner last night." | 0.09 | 0.12 | 0.02 | 1.00 | 0.01 |
| **E** "The invoice total includes 8.25% sales tax." | 0.12 | 0.04 | 0.06 | 0.01 | 1.00 |

**Reading it:** the diagonal is 1.00 (each sentence vs itself). The paraphrase pair A–B scores highest (0.66) even though they share almost no words; every unrelated pair is 0.01 to 0.16.

## Task 2: The model's limits

| Property | Value |
|---|---|
| Dimension | **384** (confirmed: `emb.shape[1] == 384`) |
| Max sequence length | **256 tokens** |
| Licence | Apache 2.0 (from the model card) |

**Truncation test:** a 362-token text vs the same text plus a new last sentence ("Actually the whole order was rejected and scrapped.") → cosine **1.0000**. Everything after token 256 was cut off and never embedded; the library only printed a warning.

**Why it matters:** embed a long MTR or contract in one piece and anything after ~256 tokens is invisible to search. That's why RAG splits documents into **chunks** (Week 6).

## Task 3: Tiny semantic search, NumPy only

[`search.py`](../labs/d35-embeddings/search.py): 30 sentences from my work (RVO Steel workflow, SMB finance rules, my AI notes). Embed all once, embed the query, `scores = doc_emb @ q`, top 3 by `argsort`.

| Query | Right sentence | Rank | Score |
|---|---|---|---|
| "Why do deliveries to clients get delayed?" | "Late shipments are usually caused by waiting on material from the mill." | #1 | 0.622 |
| "Who looks at a price offer before the client gets it?" | "Every quote is reviewed by a sales manager before it is sent to the customer." | #1 | 0.505 |
| "Which order was NOT shipped on time?" | Order 4472 did not ship on time... | #1 | 0.637 |
| "What happened with heat 9K1204?" | Heat 9K1204 failed because chromium... | #1 | 0.509 |
| "Which steel lots had too little Cr?" | Heat 9K1204 failed because chromium... | #1 | 0.447 |
| "Where do AWS charges go in the books?" | "Cloud hosting bills are booked as Utilities in our ledger." | #1 | 0.478 |

**Proof of meaning over keywords:** "price offer / client" found "quote / customer"; "deliveries delayed" found "late shipments". No shared keywords.

Two near-misses: heat 9K1204 beat heat 2B5570 by only **0.008**, and for "NOT shipped on time" the opposite sentence ("4471 shipped on time") was #2.

## Task 4: Where embeddings fail

[`failures.py`](../labs/d35-embeddings/failures.py): 8 harder queries, 5 right at #1, **3 wrong**.

### Failure 1: exact ID loses to a keyword

**Query:** "What was the chromium in heat 2B5570?"
**Returned #1 (0.724):** "Heat 9K1204 failed because chromium was 17.32..." ❌
**Right sentence at #2 (0.547):** "Heat 2B5570 failed on carbon 0.071 and nickel 10.62."

**Why:** an ID like `2B5570` has no meaning for the embedding model, but "chromium" does. The meaning-word dominates, so the wrong heat wins by a big margin. **Fix:** hybrid search, adding keyword search (BM25) for IDs, or a metadata filter `heat == "2B5570"` before ranking.

### Failure 2: negation, and no "nothing found"

**Query:** "Which orders are NOT on credit hold?"
**Returned #1 (0.585):** "Credit holds stop an order from shipping until accounting releases it." ❌ (no sentence answers this)

**Why:** "NOT" barely moves the vector, so the query lands next to the sentence about the opposite. And cosine search **always** returns a top 3: it has no way to say "no match".

### Failure 3: the opposite of every stored fact

**Query:** "Which heat passed every chemistry check?"
**Returned #1 (0.457):** "Heat 9K1204 failed because chromium was 17.32..." ❌ (no heat passed in the corpus)

**Why:** "passed" and "failed" chemistry checks sit in the same topic area, so the vectors are close. The search finds the right **topic**, not the right **answer**. #2 was a completely unrelated sentence about temperature (0.433), so scores in the 0.4s mean little here.

### What these failures teach for RAG

| Problem | Fix (Week 6) |
|---|---|
| Exact IDs, codes, part numbers | Hybrid search (BM25 + vectors) or metadata filters |
| Negation / opposite meaning | Rerank the top results with a cross-encoder or the LLM; let the LLM read and judge |
| Always returns something | A minimum score threshold, and the LLM says "I don't know." (Day 34) when the context doesn't answer |
| Long text cut at 256 tokens | Chunking |

**MTEB:** the leaderboard ranks embedding models by task; the **retrieval** column is the one that matters for RAG. all-MiniLM-L6-v2 is a small, fast, older model, a good learning baseline. For production I'd pick from the top of the retrieval column within my latency and cost budget.
