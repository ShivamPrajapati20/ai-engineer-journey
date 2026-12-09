"""Command line: python projects/p2-doc-chat/ingest.py   (run once, and again when documents change)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rag.ingest import main  # noqa: E402

main()
