# Day 30: Context window economics

Prices from the [official Claude pricing page](https://platform.claude.com/docs/en/about-claude/pricing?m=1), USD per million tokens (MTok):

| Model | Input | Output |
|---|---|---|
| Claude Haiku 5.5 (prompts up to 100K tokens) | $0.10 | $0.50 |
| Claude Haiku 5.5 (prompts over 100K tokens) | $0.50 | $2.50 |
| Claude Sonnet 5.5 | $2 | $10 |
| Claude Opus 5.5 | $4 | $20 |

## 10,000 requests × (2,000 input + 500 output tokens)

```
input  = 10,000 × 2,000 = 20M tokens
output = 10,000 × 500   =  5M tokens
```

| Model | Input cost | Output cost | **Total** |
|---|---|---|---|
| **Haiku 5.5** (my Project 1 model) | 20 × $0.10 = $2.00 | 5 × $0.50 = $2.50 | **$4.50** |
| Sonnet 5.5 | 20 × $2 = $40 | 5 × $10 = $50 | $90 |
| Opus 5.5 | 20 × $4 = $80 | 5 × $20 = $100 | $180 |

## Takeaways

- **Output tokens cost 5× input.** Here output is only 20% of the tokens but more than half of the bill. Capping `max_tokens` (Project 1 defaults to 512) is a cost control.
- **Model choice is a 40× lever:** $4.50 vs $180 for the same traffic. Start with the cheapest model that passes your evals.
- **Haiku 5.5 has a price cliff:** a prompt over 100K tokens is billed at 5× for the whole request. Long contexts (big RAG chunks, long chat history) cost real money.
