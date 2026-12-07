"""Task 4: hunt for queries where the tiny search returns the wrong sentence.

    python labs/d35-embeddings/failures.py
"""
from search import DOCS, search   # reuses the same 30 sentences and model

NONE = None   # no sentence answers this: any top hit is a wrong answer
HUNT = [
    ("Which order shipped late?", DOCS[12]),                       # 4472; generic "Late shipments..." may win
    ("Tell me about order 4471.", DOCS[11]),                       # exact ID; 4472's sentence is almost identical
    ("What was the chromium in heat 2B5570?", DOCS[3]),           # ID vs keyword: "chromium" pulls 9K1204
    ("Which plates need UT?", DOCS[5]),                            # abbreviation: UT = ultrasonic testing
    ("Which orders are NOT on credit hold?", NONE),                # negation, and no sentence answers it
    ("Which heat passed every chemistry check?", NONE),            # the opposite of every stored fact
    ("Is 0.071 percent carbon within the 304 limit?", DOCS[3]),   # numbers
    ("What do sour-service oil customers require?", DOCS[8]),     # jargon: sour service = NACE MR0175
]

for query, expected in HUNT:
    hits = search(query)
    if expected is None:
        status = "WRONG: nothing answers this, but search still returns its best guess"
    else:
        rank = next((r for r, (_, d) in enumerate(hits, 1) if d == expected), None)
        status = "right at #1" if rank == 1 else (f"WRONG: right answer only at #{rank}" if rank else "WRONG: not in top 3")
    print(f"\nQ: {query}\n   {status}")
    for score, doc in hits:
        print(f"   {score:.3f}  {doc}")
