"""Declare each callable tool once. Its schema also validates incoming arguments."""

from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel

from tools.composting import CompostInput, plan_composting
from tools.dropoff import DropOffInput, find_drop_off_options
from tools.impact import ImpactInput, calculate_waste_impact
from tools.profile import ProfileInput, update_user_profile
from tools.retrieval import SearchInput, search_knowledge
from tools.waste_items import ItemInput, classify_waste_item


@dataclass(frozen=True)
class Tool:
    description: str
    inputs: type[BaseModel]
    run: Callable

    def declaration(self, name):
        return {
            "name": name,
            "description": self.description,
            "parameters": self.inputs.model_json_schema(),
        }


# TODO: For each project tool, put its implementation in tools/, write its input
# model, import the function here, and add one Tool entry. Use function parameter
# names that match the input fields. Return small, JSON-compatible results.
# Start with read-only tools. For actions that change data, enforce permission
# and confirmation in Python before performing the action.
# Use the exposed tool name as each dictionary key. Each value must be a Tool
# with a description, a Pydantic input model, and your implementation function.
# Define input models with extra="forbid", validate required fields, and match
# field names to the function's parameters.
TOOLS: dict[str, Tool] = {
    "update_user_profile": Tool(
        "Save household size, user type or whether there is a yard, when the user states one "
        "that is not already in profile. Then continue with the request.",
        ProfileInput, update_user_profile,
    ),
    "search_knowledge": Tool(
        "Search the waste knowledge base. Use for laws, SDG 12, concepts and how-to questions. "
        "Do not use for greetings or off-topic requests. Write the query in English.",
        SearchInput,
        search_knowledge,
    ),
    "classify_waste_item": Tool(
        "Use when the user names a specific item and asks how or where to sort or throw it.",
        ItemInput, classify_waste_item,
    ),
    "calculate_waste_impact": Tool(
        "Use when the user gives a quantity of a habit and wants totals or savings. "
        "Convert daily amounts to weekly. Ask for the quantity if missing.",
        ImpactInput, calculate_waste_impact,
    ),
    "plan_composting": Tool(
        "Use when the user wants a composting plan. Ask for household size and weekly food "
        "scraps if missing. With no yard, use bokashi or bin.",
        CompostInput, plan_composting,
    ),
    "find_drop_off_options": Tool(
        "Use when the user asks where to bring or surrender a material.",
        DropOffInput, find_drop_off_options,
    ),
}
