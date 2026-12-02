# Day 25: Attention & the Transformer (focused plan, concepts only)

Day 2 of the compressed deep-learning block (Days 20 to 29). Interview level.

## 1. Tokens

Models read **tokens**, not words: `"unbelievable"` → `["un", "believ", "able"]`.

- Rough English rule: 1 token ≈ 4 characters ≈ ¾ of a word; 100 words ≈ 130 tokens.
- Cost and limits are counted in tokens. Project 1 already logs `input_tokens` and `output_tokens`.

## 2. Embeddings

Each token becomes a vector; similar meanings sit close together (Day 15).

## 3. Attention

> "The **animal** didn't cross the street because **it** was too tired."

Every token looks at every other token, decides which ones matter, and mixes their information into its own vector.

| Part | Library example | Role |
|---|---|---|
| **Query (Q)** | What you're looking for | `it`: "who am I about?" |
| **Key (K)** | The label on each book | Each word: "this is what I am" |
| **Value (V)** | The book's content | The word's actual information |

1. Match the query against every key → scores (`animal` high, `street` low).
2. Softmax turns scores into percentages.
3. Mix the values by those percentages → `it` now carries mostly "animal" information.

**Multi-head attention:** many heads in parallel, each tracking a different relationship (grammar, what refers to what, meaning). Like several critics reviewing acting, music and story separately.

## 4. Why the Transformer replaced RNNs

| RNN | Transformer |
|---|---|
| Reads one word at a time | Reads all tokens at once |
| Forgets the start of long text | Any token can look directly at any other |
| Slow, can't use GPUs well | Parallel, fast on GPUs |

Since all tokens arrive together, **position encoding** adds each token's position.

## 5. How GPT writes

An LLM only predicts **the next token**, appends it, and repeats. Autocomplete at huge scale. That's why Project 1's streaming arrives token by token.

**Context window** = how many tokens the model can see at once (its working memory). More tokens = more cost; beyond the limit, text is cut.

## Check question

**Q:** How does the model know `it` = animal?
**My answer:** Attention.
**Full answer:** The query of `it` is matched against every word's key. `animal` gets the highest score, so after softmax its value gets most of the weight, and the new vector for `it` is mostly "animal".
