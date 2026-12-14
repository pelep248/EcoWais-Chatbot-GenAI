"""Phase 0: check that Gemini accepts a tool schema built the way tools/registry.py builds it.

Put this next to main.py, then run: python smoke_test.py
"""
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field

load_dotenv(Path(__file__).resolve().parent / ".env")

from agent import controller
from tools.registry import TOOLS, Tool


class PingInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    item: str = Field(min_length=2, max_length=80)
    quantity: float = Field(ge=0, le=1000)
    area: Literal["urban", "rural"] = "urban"


TOOLS["ping"] = Tool("Use when the user says ping.", PingInput, lambda **kw: kw)

try:
    response = controller.model().invoke("ping: 2 bottles, rural area")
    print("OK. Tool calls:", response.tool_calls)
    print("Text:", response.content if not response.tool_calls else "(none)")
except Exception as error:
    print("FAILED:", type(error).__name__, str(error)[:600])
