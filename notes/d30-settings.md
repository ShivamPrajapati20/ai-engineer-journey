# Day 30: LLM core concepts, decoding settings

## Real-world note first

Current Claude models don't accept sampling knobs. In API version **2026-10-21**, `temperature`, `top_p` and `top_k` were removed for all models: sending any of them (even the default value) returns **HTTP 400**, and leaving them out uses the default sampling (temperature 1.0). Project 1 already hit this: `temperature` is validated but not sent.

So instead of calling Claude, I simulated the model's last step to see exactly what each knob does: [`labs/d30-llm/sampling.py`](../labs/d30-llm/sampling.py).

## The generation lifecycle

```
text → tokens → embeddings → transformer (forward pass) → LOGITS → sampling → next token → append → repeat → detokenize
                                                            ▲
                                          temperature and top_p act HERE
```

- **Logits** = one score per possible next token.
- Temperature and top_p **don't change the model**. They only change how we pick from the scores.

## Results (prompt: "My favourite food is", 5 runs each)

| Setting | Probabilities | 5 runs |
|---|---|---|
| temperature = 0 | pizza 100% | pizza ×5 |
| temperature = 1.2 | pizza 34%, biryani 25%, pasta 15%, sushi 10%, dosa 8%, tacos 5%, ice 3%, broccoli 1% | ice, sushi, sushi, pizza, biryani |
| top_p = 0.1 | pizza 100% | pizza ×5 |
| top_p = 1.0 | pizza 39%, biryani 26%, pasta 14%, sushi 9%, dosa 6%, tacos 4%, ice 2% | pizza, biryani, pizza, sushi, biryani |

## Conclusion per knob

| Knob | What it does | Use when |
|---|---|---|
| **Temperature** | Divides the logits before softmax. 0 = always the top token (greedy). Higher = flatter odds, so rare tokens get picked ("ice" at 1.2) | Low for facts, extraction, code. Higher for brainstorming and creative text |
| **top_p** | Keeps only the top tokens whose probabilities add up to `top_p`, drops the rest, renormalizes | Low to cut off weird long-tail tokens. 1.0 = full menu |

Change **one** knob, not both (older Claude models even rejected both at once).
