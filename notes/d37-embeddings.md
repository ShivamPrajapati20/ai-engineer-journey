# Day 37: Embeddings deep-dive

Focus: retrieval quality starts here. Measure, don't guess. Code: [`labs/d37-retrieval`](../labs/d37-retrieval).

**Corpus:** my own daily notes (`notes/d*.md`, about 93,000 characters; `revision.md` left out because it repeats them). **Test set:** 10 questions about my notes, each with an answer phrase (e.g. *"Which steel heat had too little chromium?"* → `9K1204`). A retrieved chunk counts if it contains the phrase.

**recall@3** = share of questions whose answer is in the top 3 chunks.

## Task 1: Shortlist

From the MTEB leaderboard (retrieval column), filtered to small, local, open-licence models:

| Model | Dimension | Max tokens | Licence | Why it made the list |
|---|---|---|---|---|
| `all-MiniLM-L6-v2` | 384 | 256 | Apache 2.0 | Tiny and fast; my Day 35 baseline |
| `bge-small-en-v1.5` | 384 | **512** | MIT | Trained for retrieval, double the token limit, same small size. Needs a query prefix: *"Represent this sentence for searching relevant passages: "* |

## Task 2: Both models on my corpus (187 chunks of 500 characters)

| Model | Dimension | Recall@3 |
|---|---|---|
| **all-MiniLM-L6-v2** | 384 | **90%** |
| bge-small-en-v1.5 | 384 | 80% |

On small chunks the "retrieval model" lost by one question. Both missed *"How did I pick the number of customer groups?"* (→ `elbow`).

## Task 3: Chunking three ways

[`chunking.py`](../labs/d37-retrieval/chunking.py)

| Strategy | Chunks | Size range |
|---|---|---|
| Fixed 500 characters | 187 | 409 to 500 |
| Fixed 1500, overlap 200 | 72 | 1,109 to 1,500 |
| Split on headings | 207 | **27 to 3,133** |

**Mid-sentence cut (fixed 500):** one chunk ends `"...**weighted** is bett"` and the next starts `"er. Example (990 OK, 10 fraud..."`. The word "better" is split across two chunks, and so is the idea.

Heading chunks start at `###` and end on a full sentence, but sizes vary wildly: one chunk is just `# Day 13: Training, validation, testing and overfitting` (27 characters, useless alone), and the longest (3,133 characters, ~780 tokens) is cut by any 512-token model.

## Task 4: Measure, don't guess

Every model × chunking combination, same 10 questions:

| Chunking | all-MiniLM-L6-v2 (256 tokens) | bge-small-en-v1.5 (512 tokens) |
|---|---|---|
| Fixed 500 | **90%** | 80% |
| Fixed 1500, overlap 200 | 80% | **100%** ✅ |
| Split on headings | 80% | **100%** |

**Reading it:**
- Bigger chunks hold the whole answer, so recall goes up, but only if the model can read them. MiniLM stops at 256 tokens, so 1,500-character chunks (~350 tokens) are cut and it drops to 80%. bge reads up to 512 tokens and reaches 100%.
- So the model and the chunk size must be chosen **together**. Judging the model on 500-character chunks alone would have picked the wrong one.

**Winner, now in code** ([`rag_utils.py`](../labs/d37-retrieval/rag_utils.py) → `WINNER_MODEL`, `winning_chunks()`): **bge-small-en-v1.5 + fixed 1500 characters with 200 overlap.** It tied with headings at 100%, but every chunk fits the 512-token limit, there are no tiny heading-only chunks, and it needs fewer chunks to embed and store (72 vs 207).

**Caveat:** 10 questions is a small test set; one question = 10 points. Project 2 grows this into a proper eval set.
