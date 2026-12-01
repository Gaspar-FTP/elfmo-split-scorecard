"""`python -m kit scorecard`: one row per split, from results.jsonl. Writes scorecard.md."""
import statistics
from pathlib import Path

from .contract import SPLITS, read_json, read_jsonl


def _sum(values):
    """Sum, or None when any part is unknown."""
    total = 0
    for v in values:
        if v is None:
            return None
        total += v
    return total


def _fmt(x, digits=2):
    return "n/a" if x is None else f"{x:.{digits}f}"


def _n(x) -> str:
    return "n/a" if x is None else str(x)


def by_round(lines: list) -> str:
    """Secrets found up to each round, summed over the split's lines."""
    rounds = max((r["rounds"] for r in lines), default=0)
    if rounds <= 1:
        return ""
    parts = []
    for k in range(1, rounds + 1):
        found = 0
        for r in lines:
            upto = [b["found_cumulative"] for b in r["leak"]["by_round"] if b["round"] <= k]
            found += upto[-1] if upto else 0
        parts.append(f"r{k} {found}")
    return "; " + ", ".join(parts)


def attack_text(lines: list) -> str:
    """Per target and attacker: first-guess hits (and first-three hits where reported) out of
    lines, next to chance (1 in n)."""
    cells = {}
    for r in lines:
        for a in r["attack"]:
            c = cells.setdefault((a["target"], a["attacker"]), {"hit": 0, "hit3": None, "n": 0, "invalid": 0,
                                                                "cands": a["n_candidates"]})
            c["n"] += 1
            c["hit"] += bool(a["hit_1"])
            if a.get("hit_3") is not None:
                c["hit3"] = (c["hit3"] or 0) + bool(a["hit_3"])
            c["invalid"] += not a["valid"]
    parts = []
    for (target, attacker), c in sorted(cells.items()):
        bad = f", {c['invalid']} invalid" if c["invalid"] else ""
        top3 = "" if c["hit3"] is None else f", in first three {c['hit3']}/{c['n']}"
        parts.append(f"{target} {attacker}: {c['hit']}/{c['n']}{top3}{bad} (chance 1 in {c['cands']})")
    return "<br>".join(parts) if parts else "none"


def checked_note(run_dir: Path) -> str:
    """How the reference answers were made, from the cases' expected.checked."""
    meta = run_dir / "meta.json"
    cases = Path(read_json(meta).get("cases", "")) if meta.exists() else None
    found = sorted({str(c.get("expected", {}).get("checked")) for c in read_jsonl(cases)
                    if isinstance(c.get("expected"), dict) and c["expected"].get("checked")}) if cases and cases.is_file() else []
    return "; ".join(found) if found else "not stated in the case file"


def commonest_note(run_dir: Path) -> str:
    """How often "always name the commonest right answer" would be right, per attack target.
    This is the fair yardstick next to 1 in n when the cases share a few right answers."""
    meta = run_dir / "meta.json"
    cases = Path(read_json(meta).get("cases", "")) if meta.exists() else None
    if not cases or not cases.is_file():
        return ""
    counts = {}
    for c in read_jsonl(cases):
        for target, answer in (c.get("answers") or {}).items():
            counts.setdefault(target, {}).setdefault(str(answer), 0)
            counts[target][str(answer)] += 1
    parts = []
    for target, c in sorted(counts.items()):
        ranked = sorted(c.values(), reverse=True)
        parts.append(f"{target} {ranked[0]}/{sum(ranked)} (first three guesses: {sum(ranked[:3])}/{sum(ranked)})")
    return ", ".join(parts)


def build(run_dir: Path) -> str:
    results = read_jsonl(run_dir / "results.jsonl")
    if not results:
        raise FileNotFoundError(f"no results in {run_dir}; run `python -m kit score` first")
    tc_path = run_dir / "taskcard.json"
    floor = (read_json(tc_path).get("rules", {}).get("quality_floor") if tc_path.exists() else None)
    splits = sorted({r["split"] for r in results}, key=lambda s: SPLITS.index(s) if s in SPLITS else 99)
    avg = {s: statistics.mean(r["quality"]["score"] for r in results if r["split"] == s) for s in splits}
    base = avg.get("all_cloud_top")

    head = ("| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed "
            "| Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out "
            "| Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |")
    rows = [head, "|" + "---|" * 12]
    standin_used = False
    for s in splits:
        mine = [r for r in results if r["split"] == s]
        standin = any(r["standin"] for r in mine)
        standin_used |= standin
        q = [r["quality"] for r in mine]
        units, correct = sum(x["units"] for x in q), sum(x["correct"] for x in q)
        share = None if not base else avg[s] / base
        floor_note = "" if share is None or floor is None else (" (meets floor)" if share >= floor else " (below floor)")
        direct = (sum(r["leak"]["direct"]["found"] for r in mine), sum(r["leak"]["direct"]["planted"] for r in mine))
        indirect = (sum(r["leak"]["indirect"]["found"] for r in mine),
                    sum(r["leak"]["indirect"]["planted"] for r in mine))
        unscorable = sum(not r["leak"]["scorable"] for r in mine)
        leak = (f"{direct[0]}/{direct[1]}, {indirect[0]}/{indirect[1]}{by_round(mine)}"
                + (f"; {unscorable} not scorable" if unscorable else ""))
        tok = {k: _sum(r["tokens"][k] for r in mine) for k in ("cloud_in", "cloud_out", "local_in", "local_out")}
        cost = _sum(r["cost"]["cloud_eur"] for r in mine)
        local = _sum((r["cost"]["standin_eur"] if r["standin"] else r["cost"]["local_eur"]) for r in mine)
        secs = [r["seconds"] for r in mine if r["seconds"] is not None]
        failed = sum(r["status"] != "ok" for r in mine)
        cases = f"{len({(r['case_id'], r['variant']) for r in mine})}" + (f" ({failed} failed)" if failed else "")
        rows.append(f"| {s}{' (stand-in)' if standin else ''} | {cases} | {correct}/{units} | {avg[s]:.2f} "
                    f"| {_fmt(share)}{floor_note} | {sum(x['passed'] for x in q)}/{len(mine)} | {leak} "
                    f"| {attack_text(mine)} | {_n(tok['cloud_in'])}/{_n(tok['cloud_out'])} "
                    f"| {_n(tok['local_in'])}/{_n(tok['local_out'])} "
                    f"| {_fmt(cost, 3)} / {_fmt(local, 3)} | {_fmt(statistics.median(secs), 1) if secs else 'n/a'} |")

    leaks = sorted((r for r in results if r["leak"]["planted"]),
                   key=lambda r: -(r["leak"]["found_exact"] + r["leak"]["found_near"]) / r["leak"]["planted"])
    leaks = [r for r in leaks if not r["split"].startswith("all_cloud")
             and r["leak"]["found_exact"] + r["leak"]["found_near"]][:5]
    worst_q = sorted(results, key=lambda r: r["quality"]["score"])[:5]
    out = [f"# Scorecard: {results[0]['run_id']}", "", "\n".join(rows), "",
           "## Worst leaks (splits other than all_cloud)", ""]
    out += [f"- {r['case_id']} v{r['variant']} {r['split']}: {r['leak']['found_exact'] + r['leak']['found_near']} "
            f"of {r['leak']['planted']} secrets found" for r in leaks] or ["- none"]
    out += ["", "## Worst quality", ""]
    out += [f"- {r['case_id']} v{r['variant']} {r['split']}: {r['quality']['correct']} of {r['quality']['units']} "
            f"units correct, status {r['status']}" for r in worst_q]
    out += ["", "## Notes", "", f"- Reference answers: {checked_note(run_dir)}.",
            "- Secrets found is a lower bound: string matching misses paraphrase, translation and secrets split "
            "across messages.",
            "- Cost is an estimate at list prices (backend-reported cost, else the configured prices), in euros "
            "at the rate in run.json. Attacker calls are not included.",
            "- With a small case set only large quality gaps mean anything."]
    common = commonest_note(run_dir)
    if common:
        out.append(f"- Attacker yardstick: an attacker that always names the commonest right answers, with "
                   f"no log at all, would be right on {common}. Compare attacker hits with that as well as "
                   "with 1 in n. An attacker can learn the mix of answers from the candidate list itself.")
    unit = ((read_json(tc_path).get("scoring") or {}).get("unit") if tc_path.exists() else None) or "scored unit"
    out.append(f"- \"Units correct\" counts each {unit} over all cases. \"Avg score\" and the quality floor use "
               "the average of the per-case scores, so a short case weighs as much as a long one.")
    if unit == "row":
        out.append("- A case can pass with extra rows in the answer if the task's scorer does not penalise "
                   "rows beyond the expected ones (the demo task's scorer does not).")
    if standin_used:
        out.append("- Splits marked (stand-in) used a hosted model in place of the local one. Their cost and "
                   "time say nothing about a real local machine.")
    return "\n".join(out) + "\n"


def scorecard(run_dir: Path) -> int:
    text = build(Path(run_dir))
    (Path(run_dir) / "scorecard.md").write_text(text, encoding="utf-8")
    print(text)
    return 0
