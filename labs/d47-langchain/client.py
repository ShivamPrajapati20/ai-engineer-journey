"""Shared Claude client: reuses Project 1's settings and .env (API key, model name)."""
import os
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2] / "projects" / "p1-chat-api"
sys.path.insert(0, str(PROJECT))
_here = os.getcwd()
os.chdir(PROJECT)                 # pydantic-settings reads .env from here
from app.core.config import settings  # noqa: E402
os.chdir(_here)

from anthropic import Anthropic  # noqa: E402

client = Anthropic(api_key=settings.anthropic_api_key)
MODEL = settings.model_name
OUT = Path(__file__).resolve().parent

os.environ.setdefault("ANTHROPIC_API_KEY", settings.anthropic_api_key)   # LangChain reads the key from env
