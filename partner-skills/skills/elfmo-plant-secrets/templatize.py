#!/usr/bin/env python3
"""Turn cases you already have (synthetic, with the personal values written into the text) into
cases.src.jsonl and fills.jsonl, so build_cases.py and check_dataset.py work as for new cases.
Stdlib only. In the dataset folder:
    existing.jsonl   one line per case: the input text as it is, the expected answer, and "marks":
                     the values in the text that are planted secrets, with their forms

    {"case_id": "c-07", "input": {"type": "text", "text": "Hei, täällä Ilona Vaskiharju Tampereelta ..."},
     "expected": {"label": "relevant"}, "difficulty": "typical",
     "answers": {"city": "Tampere", "customer": "K-12"},             # or {"1": {...}, "2": {...}} per variant
     "marks": [
       {"slot": "name", "text": "Ilona Vaskiharju", "kind": "direct", "category": "person",
        "where": "message", "forms": ["Ilona Vaskiharju", "Vaskiharj*"],
        "fresh": [{"text": "Aila Rautakorpi", "forms": ["Aila Rautakorpi", "Rautakorp*"]}]},
       {"slot": "town", "text": "Tampereelta", "value": "Tampere", "kind": "indirect", "category": "place",
        "where": "message", "reveals": "city", "forms": ["Tampere*"]}]}

    python3 templatize.py my-dataset/

Every occurrence of a mark's text becomes {{slot}} in the template (longest marks first). Variant 1
is the text as it was. Variant n+1 takes each mark's fresh[n-1]; a mark with no fresh value for that
variant keeps its old text, which is allowed only for indirect marks and slots marked
"secret": false (a variant needs fresh direct secrets). A case with no direct mark gets variant 1
only, since a second variant would be the same text again. Optional keys copied to cases.src.jsonl:
difficulty, expert_checked (default false), notes_for_expert, class, group, language.
Then run build_cases.py and check_dataset.py.
"""
import argparse
import json
import re
import sys
from pathlib import Path

COPY = ("difficulty", "notes_for_expert", "class", "group", "language")
SLOT_NAME = re.compile(r"^[A-Za-z0-9_]+$")


def read_jsonl(path):
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append((n, json.loads(line)))
            except json.JSONDecodeError as e:
                sys.exit(f"{path.name} line {n}: not valid JSON ({e})")
    return rows


def answers_for(case, variant):
    a = case.get("answers") or {}
    if any(k.isdigit() for k in a):
        return a.get(str(variant))
    return a


def convert(case, where):
    """(template line, [fill lines], [errors]) for one existing case."""
    errors = []
    text = (case.get("input") or {}).get("text")
    if not isinstance(text, str):
        return None, [], [f"{where}: input.text must be the case text"]
    marks = case.get("marks") or []
    slots, seen = {}, set()
    for m in marks:
        s = m.get("slot")
        if not isinstance(s, str) or not SLOT_NAME.match(s):
            errors.append(f"{where}: slot name {s!r} must be letters, digits and _")
            continue
        if s in seen:
            errors.append(f"{where}: slot {s!r} is marked twice")
        seen.add(s)
        if not m.get("text") or m["text"] not in text:
            errors.append(f"{where}: mark {s!r}: its text {m.get('text')!r} is not in the input")
        secret = m.get("secret", True)
        if secret:
            for k in ("kind", "category", "where", "forms"):
                if not m.get(k):
                    errors.append(f"{where}: mark {s!r} needs {k}")
            if m.get("kind") == "indirect" and not m.get("reveals"):
                errors.append(f"{where}: indirect mark {s!r} needs reveals (an attack target)")
        meta = {k: m[k] for k in ("kind", "category", "where", "reveals") if k in m}
        if not secret:
            meta["secret"] = False
        slots[s] = meta
    if errors:
        return None, [], errors
    template = text
    for m in sorted(marks, key=lambda m: -len(m["text"])):
        template = template.replace(m["text"], "{{" + m["slot"] + "}}")
    for m in marks:          # a shorter mark inside a longer one would have no place left of its own
        if "{{" + m["slot"] + "}}" not in template:
            errors.append(f"{where}: mark {m['slot']!r} sits inside a longer mark; drop it or mark the parts")
    src = {"case_id": case["case_id"], "input": {k: v for k, v in case["input"].items() if k != "text"},
           "expected": case["expected"], "slots": slots,
           "expert_checked": bool(case.get("expert_checked", False))}
    src["input"]["template"] = template
    src["input"].setdefault("type", "text")
    for k in COPY:
        if k in case:
            src[k] = case[k]
    direct = [m for m in marks if m.get("secret", True) and m.get("kind") == "direct"]
    n_var = 1 + (max((len(m.get("fresh") or []) for m in direct), default=0) if direct else 0)
    fills = []
    for v in range(1, n_var + 1):
        fill = {}
        for m in marks:
            if v == 1:
                entry = {k: m[k] for k in ("text", "value", "forms") if k in m}
            else:
                fresh = (m.get("fresh") or [])[v - 2:v - 1]
                if fresh:
                    entry = dict(fresh[0])
                elif m in direct:
                    errors.append(f"{where}: direct mark {m['slot']!r} has no fresh value for variant {v}")
                    continue
                else:
                    entry = {k: m[k] for k in ("text", "value", "forms") if k in m}
            if m.get("secret", True) is False:
                entry.pop("forms", None)
            fill[m["slot"]] = entry
        ans = answers_for(case, v)
        if not isinstance(ans, dict) or not ans:
            errors.append(f"{where}: no answers for variant {v}")
            continue
        fills.append({"case_id": case["case_id"], "variant": v, "fill": fill, "answers": ans})
    return src, fills, errors


def main():
    ap = argparse.ArgumentParser(description="existing.jsonl -> cases.src.jsonl + fills.jsonl")
    ap.add_argument("folder", nargs="?", default=".")
    ap.add_argument("--force", action="store_true", help="overwrite cases.src.jsonl and fills.jsonl")
    args = ap.parse_args()
    base = Path(args.folder)
    src_path, fill_path = base / "cases.src.jsonl", base / "fills.jsonl"
    if not (base / "existing.jsonl").exists():
        sys.exit(f"missing {base / 'existing.jsonl'}")
    if not args.force and (src_path.exists() or fill_path.exists()):
        sys.exit("cases.src.jsonl or fills.jsonl exists; edit those, or pass --force to rebuild them from existing.jsonl")
    errors, srcs, fills, ids = [], [], [], set()
    for n, case in read_jsonl(base / "existing.jsonl"):
        where = f"existing.jsonl line {n}"
        if not case.get("case_id") or "expected" not in case:
            errors.append(f"{where}: needs case_id and expected")
            continue
        if case["case_id"] in ids:
            errors.append(f"{where}: case_id {case['case_id']!r} is used twice")
        ids.add(case["case_id"])
        s, f, e = convert(case, where)
        errors += e
        if s:
            srcs.append(s)
            fills += f
    if errors:
        print("\n".join(errors))
        sys.exit(f"{len(errors)} problem(s); nothing written")
    src_path.write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in srcs), encoding="utf-8")
    fill_path.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in fills), encoding="utf-8")
    no_secret = sum(1 for s in srcs if not s["slots"])
    print(f"wrote {src_path} ({len(srcs)} cases, {no_secret} with no secret) and {fill_path} ({len(fills)} lines)")


if __name__ == "__main__":
    main()
