"""Types of places that may accept a material. Sample data: no real names or addresses."""
from typing import Literal

from pydantic import BaseModel, ConfigDict

PLACES = {
    "plastic": ["junk shop", "barangay MRF"],
    "paper": ["junk shop", "barangay MRF"],
    "metal": ["junk shop", "barangay MRF"],
    "glass": ["junk shop", "barangay MRF"],
    "food_scraps": ["barangay composting area, if there is one", "home compost bin"],
    "e_waste": ["LGU or accredited e-waste collection event"],
    "batteries": ["LGU special waste collection"],
    "cooking_oil": ["accredited used-oil collector (ask the LGU)"],
}


class DropOffInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    material: Literal["plastic", "paper", "metal", "glass", "food_scraps",
                      "e_waste", "batteries", "cooking_oil"]


def find_drop_off_options(material):
    return {"status": "ok", "material": material, "place_types": PLACES[material], "synthetic": True,
            "disclaimer": "Sample guidance only. Confirm with your barangay or LGU."}
