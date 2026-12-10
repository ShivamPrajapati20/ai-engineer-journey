"""Step 6: assemble the context window, with an explicit policy.

Policy
- k: retrieve top_k = 5 chunks.
- Floor: drop chunks below the floor for their score scale (cosine 0.45; reranker score tuned on
  the eval set). Weak matches add noise, not facts.
- Order: highest score first, so the best evidence is read first and survives truncation.
- Separators: each chunk in its own <source id="S1" file="..." heading="..."> tag, so the model can cite it.
- Truncation: keep adding whole chunks until the character budget (8,000 ≈ 2,000 tokens) is full;
  drop the remaining lower-scored chunks whole. Never cut a chunk in the middle.
"""
from rag.config import settings
from rag.retrieve import Hit


def build_context(hits: list[Hit]) -> tuple[str, list[Hit]]:
    kept, used = [], 0
    for hit in hits:                                   # already sorted best first
        floor = {"cosine": settings.min_score, "rerank": settings.min_rerank_score}.get(hit.kind)
        if floor is not None and hit.score < floor:    # RRF ranks have no meaningful absolute floor
            continue
        if used + len(hit.text) > settings.context_char_budget:
            break                                      # full: drop this and every lower-scored chunk
        kept.append(hit)
        used += len(hit.text)
    blocks = [f'<source id="S{i}" file="{h.source}" heading="{h.heading}">\n{h.text}\n</source>'
              for i, h in enumerate(kept, 1)]
    return "\n\n".join(blocks), kept
