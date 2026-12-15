"""Save a few durable, non-identifying facts for the current conversation."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ProfileInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    household_size: int = Field(default=0, ge=0, le=30, description="0 if not stated")
    user_type: Literal["unknown", "household", "student", "food_business"] = "unknown"
    has_yard: Literal["unknown", "yes", "no"] = "unknown"


def update_user_profile(household_size=0, user_type="unknown", has_yard="unknown"):
    given = {"household_size": household_size, "user_type": user_type, "has_yard": has_yard}
    saved = {key: value for key, value in given.items() if value not in (0, "unknown")}
    if not saved:
        return {"status": "not_found", "note": "Nothing to save."}
    return {"status": "ok", "saved": saved}
