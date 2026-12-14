"""Look up how to sort an item in data/waste_items.csv."""
import csv
import difflib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

NAMES = {}
with open(Path(__file__).resolve().parents[1] / "data" / "waste_items.csv", encoding="utf-8") as file:
    for row in csv.DictReader(file):
        for name in [row["item"], *row["aliases"].split("|")]:
            NAMES[name] = row


class ItemInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    item: str = Field(min_length=2, max_length=80, description="Item name in English")


def classify_waste_item(item):
    key = " ".join(item.lower().split())
    row = NAMES.get(key) or NAMES.get(key.removesuffix("s"))
    if not row:
        close = difflib.get_close_matches(key, NAMES, n=3, cutoff=0.75)
        return {"status": "not_found", "suggestions": close, "note": "Ask the user to confirm, or search."}
    return {"status": "ok", "item": row["item"], "category": row["category"],
            "prep": row["prep"], "synthetic": True}
