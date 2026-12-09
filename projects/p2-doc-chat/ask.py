"""Command line: python projects/p2-doc-chat/ask.py "your question" [--source d31-prompts.md]"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rag.answer import ask  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("question")
parser.add_argument("--source", help="only search this document")
args = parser.parse_args()

result = ask(args.question, args.source)
print(result.text, "\n")
for i, h in enumerate(result.sources, 1):
    mark = "cited" if i in result.cited else "     "
    print(f"[S{i}] {mark} {h.score:.3f}  {h.source} | {h.heading}")
