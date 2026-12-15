"""Run: python tests/test_memory.py (the model is replaced by a script, so no API key)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient

import agent.workflow as workflow
import main

seen = []
script = iter([
    {"tool": "update_user_profile", "args": {"household_size": 3, "has_yard": "no"}},
    {"answer": "Noted."},
    *[{"answer": "ok"}] * 8,
])


def fake_choose(state):
    seen.append(dict(state["profile"]))
    return next(script)


workflow.choose = fake_choose
client = TestClient(main.app)


def say(text):
    return client.post("/api/chat", json={"message": text}).json()


say("We are 3 in a small apartment with no yard.")
for _ in range(6):
    say("another question")
expected = {"household_size": 3, "has_yard": "no"}
print("PASS" if seen[-1] == expected else "FAIL", "profile kept beyond the 10-message window:", seen[-1])
client.post("/api/reset")
say("hello again")
print("PASS" if seen[-1] == {} else "FAIL", "profile cleared by New conversation:", seen[-1])
