"""Run: python tests/test_retrieval.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.retrieval import search_knowledge

ON = [
    "What does RA 9003 require from households?", "Is burning trash allowed?",
    "What is the barangay role in waste collection?", "Where do batteries go under RA 9003?",
    "What is extended producer responsibility?", "What is SDG 12 target 12.3?",
    "How do I start composting?", "How can I reduce food waste?",
    "How do I prepare bottles for recycling?", "Paano bawasan ang plastik?",
]
OFF = [
    "Solve my algebra homework", "Who won the basketball game?", "Write a love poem",
    "What is the weather tomorrow?", "How do I fix my laptop?",
]

passed = 0
for query, expected in [(q, "ok") for q in ON] + [(q, "not_found") for q in OFF]:
    result = search_knowledge(query)
    good = result["status"] == expected
    passed += good
    top = result["passages"][0]["title"] if "passages" in result else "-"
    print("PASS" if good else "FAIL", query, "->", top)
print(f"{passed}/{len(ON) + len(OFF)} passed")
