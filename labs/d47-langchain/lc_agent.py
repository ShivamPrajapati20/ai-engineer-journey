"""Task 3b: Day 32's date agent, LangChain-style (@tool + create_agent instead of a hand-written loop).

    python labs/d47-langchain/lc_agent.py
"""
from datetime import date

import numpy as np
from langchain.agents import create_agent
from langchain.tools import tool

from client import MODEL


@tool
def business_days_between(start: str, end: str) -> int:
    """Count Monday-Friday days from start (inclusive) to end (exclusive). Dates are YYYY-MM-DD."""
    return int(np.busday_count(start, end))


@tool
def get_today() -> str:
    """Today's date (YYYY-MM-DD)."""
    return date.today().isoformat()


agent = create_agent(
    model=f"anthropic:{MODEL}",
    tools=[business_days_between, get_today],
    system_prompt="Answer with only the final answer: a number or a YYYY-MM-DD date.",
)

QUESTIONS = [
    ("How many business days from 2026-03-02 (inclusive) to 2026-11-17 (exclusive)?",
     str(np.busday_count("2026-03-02", "2026-11-17"))),
    ("How many business days from today (inclusive) until 2027-01-29 (exclusive)?",
     str(np.busday_count(date.today().isoformat(), "2027-01-29"))),
]
for q, truth in QUESTIONS:
    result = agent.invoke({"messages": [{"role": "user", "content": q}]})
    msgs = result["messages"]
    tools_used = [tc["name"] for m in msgs for tc in getattr(m, "tool_calls", []) or []]
    answer = msgs[-1].text.strip()
    print(f"{q}\n   truth {truth} | answer {answer} {'OK' if truth in answer else 'WRONG'} | tools {tools_used}")
