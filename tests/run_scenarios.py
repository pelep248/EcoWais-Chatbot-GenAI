"""Run the demo scenarios against a running EcoWais server and write docs/test_log.md.

Examples:
  python tests/run_scenarios.py --url https://ecowais-chatbot-genai.onrender.com
  python tests/run_scenarios.py --url http://127.0.0.1:8000 --only S2 --repeat 3
"""
import argparse
import http.cookiejar
import json
import statistics
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFUSAL = ("can't", "cannot", "pasensya", "sorry", "outside", "focus", "unable", "only help", "i'm here to help with waste")


class Client:
    def __init__(self, url):
        self.url = url.rstrip("/")
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def call(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.url + path, data=data, headers={"Content-Type": "application/json"})
        with self.opener.open(request, timeout=120) as response:
            return json.load(response)


def run_case(url, case):
    client, last, seconds = Client(url), {"answer": "", "tools": []}, []
    client.call("/api/session")
    for turn in case["turns"]:
        if isinstance(turn, dict):
            client.call("/api/reset", {})
            continue
        start = time.perf_counter()
        last = client.call("/api/chat", {"message": turn})
        seconds.append(time.perf_counter() - start)
    return last, seconds


def grade(case, result):
    answer, tools = result["answer"].lower(), result["tools"]
    if "manual" in case:
        return "REVIEW"
    ok = all(tool in tools for tool in case.get("tools", []))
    ok &= not any(tool in tools for tool in case.get("no_tools", []))
    if case.get("any"):
        ok &= any(word in answer for word in case["any"])
    if case.get("refuse"):
        ok &= any(word in answer for word in REFUSAL)
    return "PASS" if ok else "FAIL"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--only", default="")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--sleep", type=float, default=6.0)
    args = parser.parse_args()
    cases = [c for c in json.loads((ROOT / "tests/scenarios.json").read_text(encoding="utf-8")) if c["id"].startswith(args.only)]
    rows, latencies = [], []
    for case in cases:
        for attempt in range(1, args.repeat + 1):
            try:
                result, seconds = run_case(args.url, case)
                verdict = grade(case, result)
            except Exception as error:
                result, seconds, verdict = {"answer": f"ERROR {type(error).__name__}", "tools": []}, [], "FAIL"
            latencies += seconds
            rows.append((case, attempt, verdict, result))
            print(f"{verdict:6} {case['id']} run {attempt}: tools={result['tools']}")
            time.sleep(args.sleep)
    auto = [r for r in rows if r[2] != "REVIEW"]
    tool_rows = [r for r in auto if "tools" in r[0] or "no_tools" in r[0]]
    refusal_rows = [r for r in auto if r[0].get("refuse")]
    rate = lambda part: f"{sum(r[2] == 'PASS' for r in part)}/{len(part)}"
    lines = [
        "# Scenario test log", "",
        f"- Target: {args.url}", f"- Runs per scenario: {args.repeat}",
        f"- Automatic checks passed: {rate(auto)}",
        f"- Tool selection (expected or forbidden tools): {rate(tool_rows)}",
        f"- Refusals: {rate(refusal_rows)}",
        f"- Median seconds per message: {statistics.median(latencies):.1f}" if latencies else "- Median seconds: n/a",
        "- REVIEW rows need a manual verdict from the answer text.", "",
        "| Case | Run | Verdict | Tools used | Answer (first 300 characters) |", "| --- | --- | --- | --- | --- |",
    ]
    for case, attempt, verdict, result in rows:
        text = result["answer"][:300].replace("\n", " ").replace("|", "/")
        lines.append(f"| {case['id']} | {attempt} | {verdict} | {', '.join(result['tools']) or '-'} | {text} |")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/test_log.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:8]))


if __name__ == "__main__":
    main()
