"""Day 30: what temperature and top_p do to the next-token choice.

The model's last step gives one score (logit) per possible next token.
Temperature and top_p only change how we PICK from those scores.
"""
import numpy as np

prompt = "My favourite food is"
tokens = [" pizza", " biryani", " pasta", " sushi", " dosa", " tacos", " ice", " broccoli"]
logits = np.array([4.0, 3.6, 3.0, 2.5, 2.2, 1.8, 1.0, -1.0])   # model scores


def probabilities(logits, temperature=1.0, top_p=1.0):
    if temperature == 0:                       # greedy: always the top token
        p = np.zeros_like(logits)
        p[np.argmax(logits)] = 1.0
        return p
    z = logits / temperature                   # temperature acts HERE, on the logits
    p = np.exp(z - z.max())
    p /= p.sum()                               # softmax
    order = np.argsort(p)[::-1]                # top_p: keep the smallest set of
    keep = np.cumsum(p[order]) - p[order] < top_p   # top tokens whose total >= top_p
    mask = np.zeros_like(p, dtype=bool)
    mask[order[keep]] = True
    p = np.where(mask, p, 0.0)
    return p / p.sum()


rng = np.random.default_rng(42)
settings = [("temperature=0", 0, 1.0), ("temperature=1.2", 1.2, 1.0),
            ("top_p=0.1", 1.0, 0.1), ("top_p=1.0", 1.0, 1.0)]

for name, t, tp in settings:
    p = probabilities(logits, t, tp)
    picks = [tokens[rng.choice(len(tokens), p=p)].strip() for _ in range(5)]
    top = ", ".join(f"{tok.strip()} {pr:.0%}" for tok, pr in zip(tokens, p) if pr > 0.005)
    print(f"\n{name}")
    print(f"  probabilities: {top}")
    print(f"  5 runs:        {picks}")