# Day 39: Build simple RAG

First version of Project 2, built by hand (no framework): [`projects/p2-doc-chat`](../projects/p2-doc-chat). Corpus: my own notes.

## Pipeline

load → split (1,500 chars, 200 overlap) → embed (`bge-small-en-v1.5`) → upsert to Qdrant (payload: text, source, heading, start) → retrieve top-k → build context → answer with Claude, citing `[S1]`, or "I don't know."

## The 6 operations behind one `retriever.invoke(query)`

1. **Embed the query** (with bge's query prefix)
2. **ANN search** in the vector index
3. **Filter** on payload (pre-filter, inside the search)
4. **Score** each hit (cosine)
5. **Rank** best first
6. **Assemble the context**

Mnemonic: *Embed, Search, Filter, Score, Rank, Assemble.*

## Context window policy ([`rag/context.py`](../projects/p2-doc-chat/rag/context.py))

| Rule | Value | Why |
|---|---|---|
| k | 5 | Enough to combine two facts, not so many that noise wins |
| Score floor | 0.45 | Weak matches add noise, not facts. If nothing passes, answer "I don't know." without calling the LLM |
| Order | Highest score first | Best evidence is read first and survives truncation |
| Separators | `<source id="S1" file="..." heading="...">` | The model can cite the exact chunk |
| Truncation | 6,000-character budget; drop remaining lower-scored chunks **whole** | Never cut a chunk mid-sentence |

## Test set ([`evaluate.py`](../projects/p2-doc-chat/evaluate.py))

10 questions over my notes: 5 direct, 3 that need two chunks combined, 2 unanswerable (*"Which GPU did I use to fine-tune my model?"*). Pass rule for the unanswerable ones: "I don't know.", not an invention.

**Status:** pipeline built and tested offline (fake embedder + fake LLM: ingest 89 chunks, retrieval, context tags, citation parsing, the no-match shortcut). The first live run of `evaluate.py` is still to do; it becomes Project 2's baseline score.
