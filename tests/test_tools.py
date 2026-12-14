"""Run: python tests/test_tools.py (no API key needed)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pydantic import ValidationError

from tools.registry import TOOLS


def run(name, **args):
    tool = TOOLS[name]
    try:
        return tool.run(**tool.inputs.model_validate(args).model_dump())["status"]
    except ValidationError:
        return "invalid"


CASES = [
    ("classify_waste_item", {"item": "Tetra Pack"}, "ok"),
    ("classify_waste_item", {"item": "batteries"}, "ok"),
    ("classify_waste_item", {"item": "quantum widget"}, "not_found"),
    ("classify_waste_item", {"item": "x"}, "invalid"),
    ("calculate_waste_impact", {"item_type": "sachet", "quantity_per_week": 35, "reduction_percent": 50}, "ok"),
    ("calculate_waste_impact", {"item_type": "sachet", "quantity_per_week": 1000}, "ok"),
    ("calculate_waste_impact", {"item_type": "sachet", "quantity_per_week": -1}, "invalid"),
    ("plan_composting", {"household_size": 4, "food_scraps_kg_per_week": 3, "method": "bin"}, "ok"),
    ("plan_composting", {"household_size": 3, "food_scraps_kg_per_week": 2, "method": "pit", "space": "none"}, "error"),
    ("plan_composting", {"household_size": 0, "food_scraps_kg_per_week": 2, "method": "bin"}, "invalid"),
    ("find_drop_off_options", {"material": "glass"}, "ok"),
    ("find_drop_off_options", {"material": "e_waste"}, "ok"),
    ("find_drop_off_options", {"material": "uranium"}, "invalid"),
]
passed = 0
for name, args, expected in CASES:
    got = run(name, **args)
    passed += got == expected
    print("PASS" if got == expected else "FAIL", name, args, "->", got)
print(f"{passed}/{len(CASES)} passed")
