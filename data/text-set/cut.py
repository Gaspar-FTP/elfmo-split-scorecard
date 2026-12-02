#!/usr/bin/env python3
"""Fixed cut for the text set: drop the heading and the closing block, keep the body.

The rule and its parameters are in cut_rule.json next to this file ("about").
No model and no per-case tuning.

    cut(text) -> str                      used by build_cases.py (partner-skills) at build time
    python3 cut.py cases.jsonl            re-applies the cut to an existing file, in place
"""
import json
import sys
from pathlib import Path

RULE = json.loads((Path(__file__).resolve().parent / "cut_rule.json").read_text(encoding="utf-8"))
LABELS = tuple(label.lower() for label in RULE["closing_labels"])


def cut(text: str) -> str:
    lines = text.split("\n")
    start = next((i + 1 for i, ln in enumerate(lines) if not ln.strip()), 0)   # after the first blank line
    end = len(lines)
    for i in range(start, len(lines)):
        if lines[i].strip().lower().startswith(LABELS):
            end = i
            break
    return "\n".join(lines[start:end]).strip("\n")


def main() -> None:
    path = Path(sys.argv[1])
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    for r in rows:
        if isinstance(r.get("input", {}).get("text"), str):
            r["input"]["cut_text"] = cut(r["input"]["text"])
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"cut_text written for {len(rows)} lines of {path}")


if __name__ == "__main__":
    main()
