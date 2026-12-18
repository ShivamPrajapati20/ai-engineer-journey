"""Two tools with Pydantic-generated schemas, argument validation, and safe dispatch.

The model ASKS for a tool; this module checks the arguments BEFORE running anything and turns
every problem into an error message the model can read and fix.
"""
import json
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

NOTES = Path(__file__).resolve().parents[2] / "notes"


# ---------- argument models: the single source of truth for each schema ----------

class SearchDocumentsArgs(BaseModel):
    query: str = Field(min_length=3, description="What to look for, in plain words")
    top_k: int = Field(default=3, ge=1, le=10, description="How many passages to return (1-10)")
    source_filter: str | None = Field(default=None, pattern=r"^d\d{2}[\w-]*\.md$",
                                      description="Only search this note file, e.g. d33-cot.md")


class GetRecordArgs(BaseModel):
    id: str = Field(pattern=r"^SO-\d{4}$", description="Sales order id, format SO-1234")


TOOLS = [
    {
        "name": "search_documents",
        "description": ("Search Shivam's study notes and return the most relevant passages with their file names. "
                        "Use for questions about what he learned, measured or decided. "
                        "Do NOT use for general knowledge, arithmetic, greetings, or anything about sales orders "
                        "(use get_record for orders)."),
        "input_schema": SearchDocumentsArgs.model_json_schema(),
    },
    {
        "name": "get_record",
        "description": ("Fetch one sales order by its exact id (format SO-1234): customer, product, status, ship date. "
                        "Do NOT use without an exact order id, and do NOT use it to search or list orders."),
        "input_schema": GetRecordArgs.model_json_schema(),
    },
]


# ---------- implementations ----------

def _chunks() -> list[tuple[str, str]]:
    out = []
    for p in sorted(NOTES.glob("d*.md")):
        text = p.read_text(encoding="utf-8")
        out += [(p.name, text[i:i + 1500]) for i in range(0, len(text), 1300)]
    return out


CHUNKS = _chunks()


def search_documents(args: SearchDocumentsArgs) -> list[dict]:
    words = set(re.findall(r"[a-z0-9]+", args.query.lower())) - {"the", "a", "of", "what", "did", "i", "my", "is", "how"}
    pool = [c for c in CHUNKS if args.source_filter in (None, c[0])]
    scored = sorted(pool, key=lambda c: -sum(c[1].lower().count(w) for w in words))
    return [{"source": s, "passage": t[:700]} for s, t in scored[: args.top_k]]


ORDERS = {   # fictional sample data
    "SO-1042": {"customer": "Gulf Coast Fabrication", "product": "304 SS plate 0.5in", "status": "shipped", "ship_date": "2026-11-20"},
    "SO-1043": {"customer": "Bayou Refining", "product": "A36 plate 2in", "status": "late: waiting on mill", "ship_date": None},
}


def get_record(args: GetRecordArgs) -> dict:
    if args.id not in ORDERS:
        raise KeyError(f"No sales order {args.id}")
    return ORDERS[args.id]


REGISTRY = {"search_documents": (SearchDocumentsArgs, search_documents),
            "get_record": (GetRecordArgs, get_record)}


def dispatch(name: str, raw_args: dict) -> tuple[str, bool]:
    """Validate, then run. Returns (content for tool_result, is_error). Never raises."""
    if name not in REGISTRY:
        return f"Unknown tool '{name}'. Available: {', '.join(REGISTRY)}", True
    model, func = REGISTRY[name]
    try:
        args = model.model_validate(raw_args)               # BEFORE execution
    except ValidationError as e:
        problems = "; ".join(f"{'.'.join(map(str, err['loc'])) or 'args'}: {err['msg']}" for err in e.errors())
        return f"Invalid arguments for {name}: {problems}. Fix them and call again.", True
    try:
        return json.dumps(func(args), default=str), False
    except Exception as e:                                   # tool failure becomes an observation
        return f"{name} failed: {type(e).__name__}: {e}", True
