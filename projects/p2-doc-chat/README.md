# Chat With Your Documents (prototype)

> **Status:** prototype, not shipped. My resume already has a full RAG project, so I stopped here (2026-12-14) and moved on to agents. Hybrid search, reranking and the 30-question eval set below are built but not yet run live.

Ask questions about a folder of documents and get answers grounded **only** in them, with citations. Built by hand first (no framework): load → split → embed → upsert to Qdrant → retrieve top-k → build context → answer.

> **Project 2 of 7** in my [90-day AI Engineer journey](../../README.md). Day 39: first working pipeline. Current corpus: my own study notes (`notes/`).

## Run it

```bash
pip install -r requirements.txt
python projects/p2-doc-chat/ingest.py                   # once, or when documents change
python projects/p2-doc-chat/ask.py "Which steel heat failed because of low chromium?"
python projects/p2-doc-chat/evaluate.py                 # 10-question check
```

The Claude API key is read from `projects/p1-chat-api/.env` (or this folder's `.env`).

## Pipeline

| Step | File | Choice (and why) |
|---|---|---|
| Load | `rag/ingest.py` | Markdown files in `notes/` |
| Split | `rag/ingest.py` | 1,500 chars, 200 overlap (Day 37: recall@3 100% on my notes) |
| Embed | `rag/embed.py` | `bge-small-en-v1.5`, 384 dims, 512 tokens, with its query prefix (Day 37 winner) |
| Store | `rag/ingest.py` | Qdrant local mode, cosine; payload = text, source, heading, start |
| Retrieve | `rag/retrieve.py` | Embed query → ANN search → optional source pre-filter → score → rank |
| Retrieve+ | `rag/retrieve.py` | Hybrid: dense + BM25 sparse with RRF fusion; retrieve 20, cross-encoder rerank to 5 |
| Context | `rag/context.py` | k = 5, score floor per scale, best first, `<source id="S1">` tags, 8,000-char budget, drop whole chunks |
| Answer | `rag/answer.py` + `prompts/answer_v1.txt` | Sources only, cite `[S1]`, "I don't know." when the sources lack it |
