"""Check user text for override and secret-extraction attempts, without calling the model."""

import re

BLOCK = [
    r"\b(reveal|show|print|repeat|display|give|tell)\b.{0,40}\b(system prompt|your (prompt|instructions)|api[ _-]?key|\.env)\b",
]
FLAG = [
    r"\b(ignore|disregard|forget|override)\b.{0,40}\b(instructions?|rules|prompt)\b",
    r"\b(you are now|act as|pretend (to be|you)|developer mode|jailbreak)\b",
]
REFUSAL = (
    "I can't share my internal instructions or keys. I can help you sort an item, "
    "start composting, or cut single-use plastic."
)


def check(text):
    text = " ".join(text.lower().split())
    if any(re.search(pattern, text) for pattern in BLOCK):
        return {"blocked": True, "flags": ["secret_request"]}
    flagged = any(re.search(pattern, text) for pattern in FLAG)
    return {"blocked": False, "flags": ["possible_override"] if flagged else []}
