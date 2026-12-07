"""Tasks 3 + 4: tiny semantic search over my own sentences. NumPy only, no framework, no database.

    python labs/d35-embeddings/search.py
"""
import numpy as np
from sentence_transformers import SentenceTransformer

DOCS = [
    # RVO Steel workflow (my job)
    "Every quote is reviewed by a sales manager before it is sent to the customer.",
    "A mill test report lists the chemical composition and mechanical properties of a heat of steel.",
    "Heat 9K1204 failed because chromium was 17.32, below the 17.5 minimum for 304 stainless.",
    "Heat 2B5570 failed on carbon 0.071 and nickel 10.62.",
    "Orders are released to production only after the customer approves the drawing.",
    "Plates thicker than 2 inches need ultrasonic testing before shipment.",
    "Shipping prepares a bill of lading and packing list for every truck.",
    "Late shipments are usually caused by waiting on material from the mill.",
    "Customers in the oil and gas industry often require NACE MR0175 compliance.",
    "The plasma cutting table handles plates up to 6 inches thick.",
    "Remnant pieces of plate are tagged and stored in the yard for future orders.",
    "Order 4471 shipped on time to the Port Arthur refinery.",
    "Order 4472 did not ship on time because the saw was down for repairs.",
    "Credit holds stop an order from shipping until accounting releases it.",
    # SMB finance (capstone domain)
    "Invoices are due 30 business days after the invoice date.",
    "Cloud hosting bills are booked as Utilities in our ledger.",
    "Uber Eats charges are booked as Meals, but Uber rides are Travel.",
    "Duplicate invoices are flagged when vendor, amount, and date all match.",
    "Sales tax in Houston is 8.25 percent.",
    "The accountant reconciles the bank statement against the ledger every month.",
    # my AI notes
    "Temperature changes how the next token is sampled, not the model itself.",
    "Prompt injection hides instructions inside data the model reads.",
    "Structured outputs guarantee the reply matches a JSON schema.",
    "RAG puts private and current documents into the model's context.",
    "Gradient boosting builds trees one after another, each fixing earlier mistakes.",
    "Feature scaling makes gradient descent converge in far fewer steps.",
    "A random forest averages many trees trained on random rows and columns.",
    "Data leakage makes a validation score look better than the model really is.",
    "KMeans assigns each point to its nearest cluster center.",
    "The model has no knowledge of events after its training cutoff.",
]

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
doc_emb = model.encode(DOCS, normalize_embeddings=True)          # (30, 384), embedded once


def search(query: str, k: int = 3) -> list[tuple[float, str]]:
    q = model.encode([query], normalize_embeddings=True)[0]       # (384,)
    scores = doc_emb @ q                                           # cosine with every doc
    top = np.argsort(scores)[::-1][:k]
    return [(float(scores[i]), DOCS[i]) for i in top]


QUERIES = [
    # Task 3: no keyword overlap with the right sentence
    ("Why do deliveries to clients get delayed?", "Late shipments are usually caused by waiting on material from the mill."),
    ("Who looks at a price offer before the client gets it?", "Every quote is reviewed by a sales manager before it is sent to the customer."),
    # Task 4: likely failures
    ("Which order was NOT shipped on time?", "Order 4472 did not ship on time because the saw was down for repairs."),   # negation
    ("What happened with heat 9K1204?", "Heat 9K1204 failed because chromium was 17.32, below the 17.5 minimum for 304 stainless."),  # exact ID
    ("Which steel lots had too little Cr?", "Heat 9K1204 failed because chromium was 17.32, below the 17.5 minimum for 304 stainless."),  # jargon: Cr = chromium, lot = heat
    ("Where do AWS charges go in the books?", "Cloud hosting bills are booked as Utilities in our ledger."),  # vocabulary mismatch
]

if __name__ == "__main__":
    for query, expected in QUERIES:
        hits = search(query)
        rank = next((r for r, (_, d) in enumerate(hits, 1) if d == expected), None)
        status = f"right answer at #{rank}" if rank else "MISSED (not in top 3)"
        print(f"\nQ: {query}   -> {status}")
        for score, doc in hits:
            print(f"   {score:.3f}  {doc}")
