"""Estimate the weight of waste from a habit. Unit weights are assumptions, not measurements."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

GRAMS = {"sachet": 2, "plastic_bag": 6, "pet_bottle": 20, "styrofoam_container": 6,
         "food_scraps_kg": 1000, "paper_kg": 1000}


class ImpactInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    item_type: Literal["sachet", "plastic_bag", "pet_bottle", "styrofoam_container",
                       "food_scraps_kg", "paper_kg"]
    quantity_per_week: float = Field(gt=0, le=1000, description="Count or kg per WEEK")
    reduction_percent: float = Field(default=0, ge=0, le=100)
    weeks: int = Field(default=52, ge=1, le=52)


def calculate_waste_impact(item_type, quantity_per_week, reduction_percent=0, weeks=52):
    total = quantity_per_week * weeks
    kg = total * GRAMS[item_type] / 1000
    return {"status": "ok", "units": round(total, 1), "weight_kg": round(kg, 2),
            "saved_units": round(total * reduction_percent / 100, 1),
            "saved_kg": round(kg * reduction_percent / 100, 2), "weeks": weeks,
            "assumed_grams_per_unit": GRAMS[item_type], "approximate": True}
