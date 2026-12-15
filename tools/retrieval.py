"""BM25 keyword retrieval over knowledge/passages.jsonl (no embeddings, no API quota)."""
import json
import math
import re
from collections import Counter
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

PATH = Path(__file__).resolve().parents[1] / "knowledge" / "passages.jsonl"
MIN_SCORE = 2.0
STOP = set(
    "a an and are about at be by can do does for from how i if in is it me my of on or our should the "
    "their them there this to us we what when where which who why with you your require required "
    "ang ng sa mga na ko mo po ba paano ano saan much many".split()
)
SYNONYMS = {
    "basura": "waste", "philippines": "philippine", "trash": "waste", "garbage": "waste", "allowed": "prohibits", "nasasayang": "wasted", "bawasan": "cutting", "plastik": "plastic", "lata": "cans", "bote": "bottles", "papel": "paper",
    "pagkain": "food", "tira": "leftovers", "tindahan": "store", "household": "households",
    "compost": "composting", "recycle": "recycling", "segregate": "segregation", "burn": "burning",
    "battery": "batteries", "sachet": "sachets", "business": "businesses",
}


def tokens(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [SYNONYMS.get(word, word) for word in words if word not in STOP]


DOCS = [json.loads(line) for line in PATH.read_text(encoding="utf-8").splitlines() if line]
COUNTS = [Counter(tokens(f"{d['title']} {d['title']} {d['topic']} {d['passage']}")) for d in DOCS]
AVERAGE = sum(sum(c.values()) for c in COUNTS) / len(COUNTS)
FREQUENCY = Counter(word for c in COUNTS for word in c)


def score(words, counts):
    length = sum(counts.values())
    total = 0.0
    for word in words:
        if counts[word]:
            idf = math.log(1 + (len(DOCS) - FREQUENCY[word] + 0.5) / (FREQUENCY[word] + 0.5))
            total += idf * counts[word] * 2.5 / (counts[word] + 1.5 * (0.25 + 0.75 * length / AVERAGE))
    return total


class SearchInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(min_length=2, max_length=200)


def search_knowledge(query):
    words = set(tokens(query))
    ranked = sorted(((score(words, c), i) for i, c in enumerate(COUNTS)), reverse=True)[:3]
    hits = [
        {key: DOCS[i][key] for key in ("title", "passage", "synthetic")} | {"score": round(s, 2)}
        for s, i in ranked
        if s >= MIN_SCORE and s >= ranked[0][0] * 0.65
    ]
    if not hits:
        return {"status": "not_found", "note": "No relevant passage. Say you do not have this information."}
    return {"status": "ok", "passages": hits}
