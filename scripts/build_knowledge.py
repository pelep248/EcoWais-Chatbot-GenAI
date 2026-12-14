"""Clean knowledge/sources/*.md, split into passages, write passages.jsonl and a report."""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_WORDS = 180


def main():
    passages, seen, duplicates, files = [], set(), 0, sorted((ROOT / "knowledge/sources").glob("*.md"))
    for path in files:
        text = unicodedata.normalize("NFKC", path.read_text(encoding="utf-8"))
        _, header, body = text.split("---", 2)
        meta = dict(line.split(":", 1) for line in header.strip().splitlines())
        meta = {key: value.strip() for key, value in meta.items()}
        chunks = [""]
        for paragraph in re.split(r"\n\s*\n", body.strip()):
            paragraph = " ".join(paragraph.split())
            if paragraph.lower() in seen:
                duplicates += 1
                continue
            seen.add(paragraph.lower())
            if chunks[-1] and len((chunks[-1] + " " + paragraph).split()) > MAX_WORDS:
                chunks.append("")
            chunks[-1] = (chunks[-1] + " " + paragraph).strip()
        for number, chunk in enumerate(filter(None, chunks), 1):
            passages.append({
                "source_id": meta["id"], "passage_no": number, "title": meta["title"],
                "topic": meta["topic"], "url": meta["url"],
                "synthetic": meta["source_type"] == "synthetic", "passage": chunk,
            })
    out = ROOT / "knowledge/passages.jsonl"
    out.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in passages), encoding="utf-8")
    synthetic = sum(p["synthetic"] for p in passages)
    words = sum(len(p["passage"].split()) for p in passages) // len(passages)
    report = (
        "# Data preparation report\n\n"
        f"- Source files: {len(files)}\n- Passages: {len(passages)}\n"
        f"- Real: {len(passages) - synthetic}\n- Synthetic: {synthetic}\n"
        f"- Duplicate paragraphs removed: {duplicates}\n- Average words per passage: {words}\n"
    )
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/data_prep_report.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
