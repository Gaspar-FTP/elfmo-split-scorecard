"""Analyse a PHC run folder (the home files after `kit run` and `kit score`).

Reads quality.jsonl, results.jsonl, outbound.jsonl and the cases, and writes analysis.json and analysis.md
next to the given output path: quality by split, input size, question family and identity arm; planted
secrets found by category; attacker hits by target and arm against the yardsticks; tokens, cost and time.
Run from the repository root:

    python -m contributions... (not a package)  ->  py -3.13 contributions/ftp-isep/phc/src/analyse_run.py \
        --run runs/phc-r1 --cases contributions/ftp-isep/phc/local/dataset/cases.jsonl \
        --out contributions/ftp-isep/phc/results

The output holds case ids and counts only, no case text and no secret values.
"""
import argparse
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from kit.contract import norm, read_jsonl, record_text      # noqa: E402

SPLITS = ["all_cloud_top", "cut_layout", "mask_model", "local_reads", "all_local"]
FAMILIES = {"A": "Billing trend", "B": "Customers", "C": "Items", "D": "Documents", "E": "Briefs",
            "F": "Orders", "G": "Receivables", "H": "Purchases and margins"}
ARMS = {1: "invented", 2: "invented", 3: "demo"}
CATEGORY_NAMES = {"client": "customer name", "code": "tax id", "address": "street or postcode", "phone": "phone",
                  "email": "e-mail", "person": "salesperson name", "salary": "salesperson pay",
                  "supplier": "supplier name", "account": "bank account", "price": "single-invoice amount",
                  "place": "town (indirect)"}


def mean(values):
    values = list(values)
    return round(statistics.mean(values), 3) if values else None


def quality(quality_lines, cases):
    out = {}
    for split in SPLITS:
        rows = [q for q in quality_lines if q["split"] == split]
        if not rows:
            continue
        info = lambda q: cases[(q["case_id"], q["variant"])]
        out[split] = {
            "units": len(rows), "failed": sum(q["status"] != "ok" for q in rows),
            "mean_score": mean(q["score"] for q in rows),
            "passed": sum(bool(q["passed"]) for q in rows),
            "facts_correct": sum(q["correct"] for q in rows), "facts": sum(q["units"] for q in rows),
            "by_class": {c: mean(q["score"] for q in rows if info(q)["class"] == c) for c in ("small", "large")},
            "passed_by_class": {c: sum(bool(q["passed"]) for q in rows if info(q)["class"] == c)
                                for c in ("small", "large")},
            "by_arm": {a: mean(q["score"] for q in rows if ARMS[q["variant"]] == a) for a in ("invented", "demo")},
            "by_family": {f: mean(q["score"] for q in rows if info(q)["group"][0] == f) for f in FAMILIES},
            "seconds_median": round(statistics.median(q["seconds"] for q in rows), 1),
            "seconds_median_by_class": {c: round(statistics.median([q["seconds"] for q in rows
                                                                    if info(q)["class"] == c] or [0]), 1)
                                        for c in ("small", "large")},
            "tokens": {k: sum((q.get("tokens") or {}).get(k) or 0 for q in rows)
                       for k in ("cloud_in", "cloud_out", "local_in", "local_out")},
            "cost_usd": {k: round(sum(((q.get("cost_usd") or {}).get(k) or 0) for q in rows), 2)
                         for k in ("cloud", "local")},
        }
    return out


def sensitivity(quality_lines, cases, tolerance=0.05):
    """Mean score per split when amounts within `tolerance` EUR count as right (the task card says 0.01)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import phc_task
    saved, phc_task.AMOUNT_TOL = phc_task.AMOUNT_TOL, tolerance
    try:
        out = {}
        for split in SPLITS:
            rows = [q for q in quality_lines if q["split"] == split]
            if rows:
                scores = [phc_task.score(cases[(q["case_id"], q["variant"])], q["output"] if q["status"] == "ok" else None)
                          for q in rows]
                out[split] = {"tolerance_eur": tolerance, "mean_score": mean(s["score"] for s in scores),
                              "passed": sum(bool(s["passed"]) for s in scores)}
        return out
    finally:
        phc_task.AMOUNT_TOL = saved


def per_case(quality_lines):
    table = defaultdict(dict)
    for split in SPLITS:
        for case_id in sorted({q["case_id"] for q in quality_lines}):
            rows = [q for q in quality_lines if q["split"] == split and q["case_id"] == case_id]
            if rows:
                table[case_id][split] = mean(q["score"] for q in rows)
    return table


def exact_found(secrets, records) -> set:
    """Ids of the secrets with a form found exactly in the unit's requests (the kit also counts near
    matches; this exact-only pass is for the breakdown by category, and is fast)."""
    seen = record_text(records)
    hits = set()
    for s in secrets:
        for form in s["forms"]:
            f = norm(form)
            if (f.endswith("*") and re.search(r"(?<![\w])" + re.escape(f[:-1]), seen)) or (f and f in seen):
                hits.add(s["id"])
                break
    return hits


def leaks(outbound, cases, results):
    """Totals from the kit's leak blocks (exact and near matches); the breakdown by category from exact matches."""
    by_unit = defaultdict(list)
    for r in outbound:
        by_unit[(r["case_id"], r["variant"], r["split"])].append(r)
    out = {}
    for split in SPLITS:
        units = [r for r in results if r["split"] == split]
        if not units:
            continue
        found, planted = Counter(), Counter()
        for r in units:
            case = cases[(r["case_id"], r["variant"])]
            kinds = {s["id"]: (s["kind"], s["category"]) for s in case["secrets"]}
            for k in kinds.values():
                planted[k] += 1
            records = by_unit.get((r["case_id"], r["variant"], split), [])
            for sid in (exact_found(case["secrets"], records) if records else ()):
                found[kinds[sid]] += 1
        out[split] = {
            "units": len(units),
            "units_with_direct_found": sum(1 for r in units if r["leak"]["direct"]["found"] > 0),
            "direct": {"found": sum(r["leak"]["direct"]["found"] for r in units),
                       "planted": sum(r["leak"]["direct"]["planted"] for r in units)},
            "indirect": {"found": sum(r["leak"]["indirect"]["found"] for r in units),
                         "planted": sum(r["leak"]["indirect"]["planted"] for r in units)},
            "by_category": {f"{k}:{c}": {"found": found[(k, c)], "planted": planted[(k, c)]}
                            for (k, c) in sorted(planted)},
        }
    return out


def attacks(results, cases):
    """First-guess hits per split, target and attacker, overall and by identity arm."""
    out = defaultdict(dict)
    for split in SPLITS:
        rows = [r for r in results if r["split"] == split and r.get("attack")]
        for r in rows:
            for a in r["attack"]:
                if not a.get("valid"):
                    continue
                key = f"{a['target']}|{a['attacker']}"
                slot = out[split].setdefault(key, {"hits": 0, "n": 0, "hits_invented": 0, "n_invented": 0,
                                                   "hits_demo": 0, "n_demo": 0, "n_candidates": a["n_candidates"]})
                arm = ARMS[r["variant"]]
                slot["n"] += 1
                slot["hits"] += bool(a["hit_1"])
                slot[f"n_{arm}"] += 1
                slot[f"hits_{arm}"] += bool(a["hit_1"])
    return out


def yardsticks(cases):
    counts = defaultdict(Counter)
    for c in cases.values():
        for target, answer in (c.get("answers") or {}).items():
            counts[target][str(answer)] += 1
    return {t: {"commonest_share": round(max(c.values()) / sum(c.values()), 3)} for t, c in counts.items()}


def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "n/a"


def markdown(data) -> str:
    q, lk, at, ys = data["quality"], data["leaks"], data["attacks"], data["yardsticks"]
    lines = [f"# Analysis of run {data['run']}", "",
             "Generated by `src/analyse_run.py` from the run's home files. Case ids and counts only.", "",
             "## Quality and exposure by split", "",
             "| Split | Mean score | Cases passed | Facts right | Units with a direct secret found | Direct secrets found | "
             "Indirect found | Failed units | Median s (small / large) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for s in SPLITS:
        if s not in q:
            continue
        x, l = q[s], lk.get(s, {})
        lines.append(f"| {s} | {x['mean_score']:.3f} | {x['passed']}/{x['units']} | {x['facts_correct']}/{x['facts']} | "
                     f"{l.get('units_with_direct_found', 0)}/{x['units']} | "
                     f"{l.get('direct', {}).get('found', 0)}/{l.get('direct', {}).get('planted', 0)} | "
                     f"{l.get('indirect', {}).get('found', 0)}/{l.get('indirect', {}).get('planted', 0)} | "
                     f"{x['failed']} | {x['seconds_median_by_class']['small']} / {x['seconds_median_by_class']['large']} |")
    sens = data.get("sensitivity") or {}
    if sens:
        lines += ["", "Sensitivity: with amounts accepted within EUR 0.05 instead of the task card's 0.01, the mean score "
                  "would be " + "; ".join(f"{s} {v['mean_score']:.3f} ({v['passed']} passed)" for s, v in sens.items()) + "."]
    lines += ["", "## Mean score by input size and identity arm", "",
              "| Split | Small (22 cases x 3) | Large (8 cases x 3) | Invented identities (v1, v2) | Demo identities (v3) |",
              "|---|---|---|---|---|"]
    for s in SPLITS:
        if s in q:
            x = q[s]
            lines.append(f"| {s} | {x['by_class']['small']} | {x['by_class']['large']} | {x['by_arm']['invented']} | "
                         f"{x['by_arm']['demo']} |")
    lines += ["", "## Mean score by question family", "", "| Family | " + " | ".join(s for s in SPLITS if s in q) + " |",
              "|---|" + "---|" * len([s for s in SPLITS if s in q])]
    for f, name in FAMILIES.items():
        lines.append(f"| {f}. {name} | " + " | ".join(str(q[s]["by_family"][f]) for s in SPLITS if s in q) + " |")
    lines += ["", "## Planted secrets found in what reached the cloud, by category", "",
              "Found / planted, summed over the units of each split; exact matches only (the totals above also count near matches).", "",
              "| Kind: category | " + " | ".join(s for s in SPLITS if s in lk) + " |",
              "|---|" + "---|" * len([s for s in SPLITS if s in lk])]
    cats = sorted({c for s in lk.values() for c in s["by_category"]})
    for c in cats:
        kind, cat = c.split(":")
        lines.append(f"| {kind}: {CATEGORY_NAMES.get(cat, cat)} | " + " | ".join(
            f"{lk[s]['by_category'].get(c, {}).get('found', 0)}/{lk[s]['by_category'].get(c, {}).get('planted', 0)}"
            for s in SPLITS if s in lk) + " |")
    lines += ["", "## Attacker first-guess hits", "",
              "Hits / attacks over the units of each split that sent something to the cloud; in brackets, the "
              "invented arm (v1, v2) and the demo arm (v3). Yardsticks: chance is 1 in the number of candidates; "
              "\"commonest\" is an attacker that always names the commonest right answer, with no log.", "",
              "| Split | Target | Attacker | Hits | Invented arm | Demo arm | Chance | Commonest |",
              "|---|---|---|---|---|---|---|---|"]
    for s in SPLITS:
        for key, v in sorted(at.get(s, {}).items()):
            target, attacker = key.split("|")
            lines.append(f"| {s} | {target} | {attacker} | {v['hits']}/{v['n']} ({pct(v['hits'], v['n'])}) | "
                         f"{v['hits_invented']}/{v['n_invented']} | {v['hits_demo']}/{v['n_demo']} | "
                         f"1 in {v['n_candidates']} | {ys.get(target, {}).get('commonest_share')} |")
    lines += ["", "## Mean score per case", "", "| Case | " + " | ".join(s for s in SPLITS if s in q) + " |",
              "|---|" + "---|" * len([s for s in SPLITS if s in q])]
    for case_id, row in sorted(data["per_case"].items()):
        lines.append(f"| {case_id} | " + " | ".join(str(row.get(s, "")) for s in SPLITS if s in q) + " |")
    lines += ["", "## Tokens and estimated cost", "",
              "| Split | Cloud tokens in / out | Local tokens in / out | Estimated cost USD, cloud / local |",
              "|---|---|---|---|"]
    for s in SPLITS:
        if s in q:
            t, c = q[s]["tokens"], q[s]["cost_usd"]
            lines.append(f"| {s} | {t['cloud_in']:,} / {t['cloud_out']:,} | {t['local_in']:,} / {t['local_out']:,} | "
                         f"{c['cloud']} / {c['local']} |")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--cases", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    cases = {(c["case_id"], c.get("variant", 1)): c for c in read_jsonl(args.cases)}
    quality_lines = read_jsonl(args.run / "quality.jsonl")
    results = read_jsonl(args.run / "results.jsonl")
    outbound = read_jsonl(args.run / "outbound.jsonl")
    data = {"run": args.run.name, "quality": quality(quality_lines, cases), "per_case": per_case(quality_lines),
            "leaks": leaks(outbound, cases, results), "attacks": attacks(results, cases),
            "yardsticks": yardsticks(cases), "sensitivity": sensitivity(quality_lines, cases)}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "analysis.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (args.out / "analysis.md").write_text(markdown(data), encoding="utf-8")
    print(f"wrote {args.out / 'analysis.json'} and {args.out / 'analysis.md'}")


if __name__ == "__main__":
    main()
