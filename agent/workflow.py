"""Run a bounded decide → tool → decide loop, then return the reply."""

import json
import logging
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import ValidationError

from agent.controller import choose
from agent.guard import REFUSAL, check
from tools.registry import TOOLS

MAX_DECISIONS = 5
logger = logging.getLogger(__name__)


class State(TypedDict):
    query: str
    history: list[dict]
    observations: list[dict]
    decision: dict
    steps: int
    answer: str
    flags: list[str]
    profile: dict


def input_guard(state):
    result = check(state["query"])
    update = {"flags": result["flags"]}
    if result["blocked"]:
        update["answer"] = REFUSAL
    return update


def finalize(state):
    answer = state["answer"]
    if any(item["result"].get("status") == "error" for item in state["observations"]):
        answer += "\n\nNote: one of my tools could not complete, so this answer may be incomplete."
    titles = [
        passage["title"]
        for item in state["observations"]
        for passage in item["result"].get("passages", [])
    ]
    footer = "\n\nSources searched: " + "; ".join(dict.fromkeys(titles)) if titles else ""
    return {"answer": answer[: 4000 - len(footer)] + footer}


def decide(state):
    if state["steps"] >= MAX_DECISIONS:
        return {"answer": "I reached my step limit. Try asking for one thing at a time."}
    try:
        decision = choose(state)
    except Exception as error:
        # Log the error type only. Provider exception text can contain sensitive data.
        logger.warning("Model request failed (%s)", type(error).__name__)
        return {"answer": "The model could not respond. Try again shortly or check the server settings."}
    return {"decision": decision, "answer": decision.get("answer", ""), "steps": state["steps"] + 1}


def execute_tool(state):
    decision = state["decision"]
    name = decision["tool"]
    tool = TOOLS.get(name)
    if tool is None:
        result = {"status": "error", "detail": "This tool is not available."}
    else:
        try:
            args = tool.inputs.model_validate(decision["args"])
            result = tool.run(**args.model_dump())
            # TODO: Make each custom tool return only the small result the model needs.
            if len(json.dumps(result, ensure_ascii=False)) > 4000:
                result = {"status": "error", "detail": "The tool result is too large. Narrow the request."}
        except ValidationError:
            result = {"status": "error", "detail": "Tool inputs are missing or invalid."}
        except Exception as error:
            logger.warning("Tool %s failed (%s)", name, type(error).__name__)
            result = {"status": "error", "detail": "The tool failed. Try a different request."}
    profile = state["profile"]
    if name == "update_user_profile" and result.get("status") == "ok":
        profile = {**profile, **result["saved"]}
    return {"observations": state["observations"] + [{"tool": name, "result": result}], "profile": profile}


def next_step(state):
    # TODO: If your project needs a new route, add it here and explain it in
    # your diagram. Keep a stopping condition for every route.
    return "finish" if state["answer"] else "tool"


builder = StateGraph(State)
builder.add_node("input_guard", input_guard)
builder.add_node("finalize", finalize)
builder.add_node("decide", decide)
builder.add_node("tool", execute_tool)
builder.add_edge(START, "input_guard")
builder.add_conditional_edges(
    "input_guard", lambda s: "finalize" if s["answer"] else "decide", ["finalize", "decide"]
)
builder.add_edge("finalize", END)
builder.add_conditional_edges("decide", next_step, {"finish": "finalize", "tool": "tool"})
builder.add_edge("tool", "decide")
graph = builder.compile()


def reply(query, history, profile=None):
    result = graph.invoke({
        "query": query,
        "history": history,
        "observations": [],
        "decision": {},
        "steps": 0,
        "answer": "",
        "flags": [],
        "profile": profile or {},
    })
    return {"answer": result["answer"], "tools": [item["tool"] for item in result["observations"]],
            "profile": result["profile"]}
