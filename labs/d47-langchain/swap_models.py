"""Task 2: one code path, two models, one config change. Same 5 questions through the same interface.

    python labs/d47-langchain/swap_models.py
To add another provider: install its package (e.g. langchain-openai), set its API key, add "openai:<model>" below.
"""
from langchain.chat_models import init_chat_model

from client import MODEL

MODELS = [f"anthropic:{MODEL}", "anthropic:claude-sonnet-5-5"]     # <- the only thing that changes
QUESTIONS = [
    ("What HTTP status code means 'too many requests'?", "429"),
    ("What is the default port of PostgreSQL?", "5432"),
    ("In Python, what does len([1, 2, 3]) return?", "3"),
    ("What does the SQL keyword DISTINCT remove?", "duplicate"),
    ("Which HTTP method is idempotent: POST or PUT?", "PUT"),
]

for spec in MODELS:
    model = init_chat_model(spec, max_tokens=2000)
    answers = [model.invoke(f"Answer in one short sentence. {q}").text for q, _ in QUESTIONS]
    ok = sum(expected.lower() in a.lower() for a, (_, expected) in zip(answers, QUESTIONS))
    print(f"{spec:<34} {ok}/{len(QUESTIONS)} correct")
