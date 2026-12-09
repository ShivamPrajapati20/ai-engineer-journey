"""Ask a question: retrieve -> build context -> answer from the context only, with citations."""
import re
from dataclasses import dataclass

from anthropic import Anthropic

from rag.config import ROOT, settings
from rag.context import build_context
from rag.retrieve import Hit, retrieve

SYSTEM = (ROOT / "prompts" / "answer_v1.txt").read_text(encoding="utf-8")
client = Anthropic(api_key=settings.anthropic_api_key)


@dataclass
class Answer:
    text: str
    sources: list[Hit]            # chunks that were in the context, in S1, S2... order
    cited: list[int]              # source numbers the answer actually cites


def ask(question: str, source: str | None = None) -> Answer:
    context, kept = build_context(retrieve(question, source))
    if not kept:                                   # nothing above the score floor: don't even call the LLM
        return Answer("I don't know. No document matched the question closely enough.", [], [])
    msg = client.messages.create(
        model=settings.llm_model, max_tokens=4000, system=SYSTEM,
        messages=[{"role": "user", "content": f"<sources>\n{context}\n</sources>\n\n<question>{question}</question>"}],
    )
    text = "".join(b.text for b in msg.content if b.type == "text").strip() or f"[empty, stop_reason={msg.stop_reason}]"
    cited = sorted({int(n) for n in re.findall(r"\[S(\d+)\]", text) if 1 <= int(n) <= len(kept)})
    return Answer(text, kept, cited)
