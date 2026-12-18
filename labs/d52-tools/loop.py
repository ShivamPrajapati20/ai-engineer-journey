"""A hand-built agent loop with the guards from Day 51: step budget, repeat guard, errors back to the model."""
import json
from dataclasses import dataclass, field

from client import MODEL, client
from tools import TOOLS, dispatch


@dataclass
class Run:
    answer: str
    status: str                      # "answered" or "budget_exhausted"
    steps: int
    tool_calls: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0


def run_agent(question: str, max_steps: int = 5, tools: list | None = TOOLS, system: str = "") -> Run:
    messages = [{"role": "user", "content": question}]
    run, seen = Run("", "budget_exhausted", 0), set()
    for step in range(1, max_steps + 1):
        kwargs = {"tools": tools} if tools else {}
        resp = client.messages.create(model=MODEL, max_tokens=4000, system=system or "Be brief.",
                                      messages=messages, **kwargs)
        run.steps, run.input_tokens, run.output_tokens = step, run.input_tokens + resp.usage.input_tokens, \
            run.output_tokens + resp.usage.output_tokens
        if resp.stop_reason != "tool_use":                      # success path: a final answer
            run.answer = "".join(b.text for b in resp.content if b.type == "text").strip()
            run.status = "answered"
            return run
        results = []
        for b in resp.content:
            if b.type != "tool_use":
                continue
            key = (b.name, json.dumps(b.input, sort_keys=True))
            if key in seen:                                     # repeat guard
                content, is_error = "You already made this exact call. Use the earlier result or answer.", True
            else:
                seen.add(key)
                content, is_error = dispatch(b.name, b.input)   # validated, never raises
            run.tool_calls.append(f"{b.name}({json.dumps(b.input)})")
            if is_error:
                run.errors.append(content)
            results.append({"type": "tool_result", "tool_use_id": b.id, "content": content, "is_error": is_error})
        messages += [{"role": "assistant", "content": resp.content}, {"role": "user", "content": results}]
    run.answer = f"Stopped: step budget of {max_steps} used up before a final answer."   # budget path
    return run
