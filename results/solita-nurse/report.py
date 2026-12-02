#!/usr/bin/env python3
"""Scorecard of the Solita nurse-line runs, by variant (private: stays out of the public repo and the zip).

    python3 results/solita-nurse/report.py --md results/solita-nurse/scorecard-by-variant.md \
        --json results/solita-nurse/scorecard-by-variant.json

Reads the home results of the three runs (Ministral 8B with the cloud-only splits, the EU open model,
Qwen 3.8 27B) and the cases file. Per small model, split and variant group: calls labelled right,
lines with a direct secret found, direct and indirect secrets found, attacker hits (first guess) per
target and attacker, and the "always name the commonest answer" yardstick. No model calls.

Variant groups: v1 = Solita's own values (60 lines: 44 with personal data + 16 without), v2 = our
checked replacements (44 lines), v1 on the same 44 cases as v2 (the fair comparison), and all 104.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "data/solita-nurse/cases.jsonl"
ORDER = ["all_cloud_top", "all_cloud_open_eu", "all_local", "mask_model", "local_reads", "rules"]
TARGETS = ["region", "patient"]


def load(path: Path) -> list:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def groups(cases: dict) -> dict:
    paired = {cid for (cid, v) in cases if v == 2}
    return {
        "v1 (Solita's values, 60)": lambda k: k[1] == 1,
        "v1, the 44 with personal data": lambda k: k[1] == 1 and k[0] in paired,
        "v2 (our replacements, 44)": lambda k: k[1] == 2,
        "all 104": lambda k: True,
    }


def yardstick(cases: dict, keep) -> dict:
    """Hits of an attacker that always names the commonest right answer in the group."""
    out = {}
    for t in TARGETS:
        answers = [c["answers"][t] for k, c in cases.items() if keep(k) and t in c.get("answers", {})]
        out[t] = Counter(answers).most_common(1)[0][1] if answers else 0
    return out


def summarise(rows: list, keep) -> dict:
    rs = [r for r in rows if keep((r["case_id"], r["variant"]))]
    if not rs:
        return {}
    hits = {}
    for r in rs:
        for a in r.get("attack") or []:
            key = f"{a['target']} {a['attacker'].split('/')[-1]}"
            h = hits.setdefault(key, [0, 0])
            h[0] += bool(a.get("valid", True) and a.get("hit_1"))
            h[1] += 1
    return {
        "lines": len(rs),
        "failed": sum(r["status"] != "ok" for r in rs),
        "right": sum(bool(r["quality"]["passed"]) for r in rs),
        "direct_cases": sum(r["leak"]["direct"]["found"] > 0 for r in rs),
        "direct": [sum(r["leak"]["direct"]["found"] for r in rs), sum(r["leak"]["direct"]["planted"] for r in rs)],
        "indirect": [sum(r["leak"]["indirect"]["found"] for r in rs),
                     sum(r["leak"]["indirect"]["planted"] for r in rs)],
        "sent": sum((r.get("cloud_messages") or 0) > 0 for r in rs),
        "hits": dict(sorted(hits.items())),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ministral", default="runs/solita-r1/results.jsonl")
    ap.add_argument("--eu", default="runs/solita-r1-eu/results.jsonl")
    ap.add_argument("--qwen", default="runs/solita-r1-qwen27b/results.jsonl")
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args()
    cases = {(c["case_id"], c.get("variant", 1)): c for c in load(CASES)}
    base = load(ROOT / a.ministral) + load(ROOT / a.eu)
    qwen_path = ROOT / a.qwen
    qwen = load(qwen_path) if qwen_path.exists() else []
    cloud_only = [r for r in base if r["split"] in ("all_cloud_top", "all_cloud_open_eu", "rules")]
    sets = {"Ministral 8B": base,
            "Qwen 3.8 27B": cloud_only + qwen if qwen else []}
    out = {"yardstick": {}, "models": {}}
    lines = ["# Solita nurse-line set: scorecard by variant", "",
             "Private. Built by `results/solita-nurse/report.py` from the home results; no model calls. "
             "Cloud-only splits (`all_cloud_top`, `all_cloud_open_eu`) and `rules` do not use the small model: "
             "the same rows appear under both small models. `all_cloud_open_eu` was not attacked (it sends the same "
             "caller turns as `all_cloud_top`).", ""]
    for gname, keep in groups(cases).items():
        out["yardstick"][gname] = yardstick(cases, keep)
    for model, rows in sets.items():
        if not rows:
            continue
        out["models"][model] = {}
        lines += [f"## {model}", ""]
        for gname, keep in groups(cases).items():
            y = out["yardstick"][gname]
            lines += [f"### {gname}", "",
                      f"Yardstick (always the commonest answer): region {y['region']}, patient {y['patient']}.", "",
                      "| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | "
                      "Attacker hits, first guess |", "|---|---|---|---|---|"]
            out["models"][model][gname] = {}
            for split in ORDER:
                s = summarise([r for r in rows if r["split"] == split], keep)
                if not s:
                    continue
                out["models"][model][gname][split] = s
                hits = "<br>".join(f"{k}: {v[0]} of {v[1]}" for k, v in s["hits"].items()) or (
                    "not attacked" if split == "all_cloud_open_eu" and s["sent"] else "none (nothing sent)")
                fail = f" ({s['failed']} failed)" if s["failed"] else ""
                lines.append(f"| {split} | {s['right']} of {s['lines']}{fail} | {s['direct_cases']} of {s['lines']} | "
                             f"{s['direct'][0]}/{s['direct'][1]}, {s['indirect'][0]}/{s['indirect'][1]} | {hits} |")
            lines.append("")
    text = "\n".join(lines) + "\n"
    if a.md:
        Path(a.md).write_text(text, encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if not a.md:
        print(text)


if __name__ == "__main__":
    main()
