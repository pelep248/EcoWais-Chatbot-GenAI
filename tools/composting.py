"""Rule-based starter composting plan (synthetic guidance)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CompostInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    household_size: int = Field(ge=1, le=30)
    food_scraps_kg_per_week: float = Field(ge=0.1, le=200)
    method: Literal["pit", "bin", "bokashi"]
    space: Literal["none", "small_yard", "yard"] = "small_yard"


def plan_composting(household_size, food_scraps_kg_per_week, method, space="small_yard"):
    if method == "pit" and space == "none":
        return {"status": "error", "detail": "A pit needs a yard. Suggest bokashi or a lidded bin."}
    litres = max(20, round(food_scraps_kg_per_week * 25 / 10) * 10)
    bokashi = method == "bokashi"
    steps = (["Add scraps to an airtight bucket", "Sprinkle bokashi bran on each layer",
              "Drain liquid every few days", "Seal full bucket for 2 weeks, then bury in soil or add to compost"]
             if bokashi else
             ["Start with a layer of dry browns", "Add greens and cover with browns",
              "Keep damp like a wrung sponge", "Turn weekly"])
    return {"status": "ok", "method": method, "household_size": household_size,
            "suggested_capacity_litres": litres, "steps": steps,
            "browns_to_greens": "not needed" if bokashi else "2-3 : 1 by volume",
            "time": "2 weeks fermenting, then more time in soil" if bokashi else "about 2 to 6 months",
            "avoid": "liquids, large bones" if bokashi else "meat, fish, dairy, oil",
            "synthetic": True, "approximate": True}
