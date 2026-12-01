"""`python -m kit examples`: home-only view of one case, to pick examples for a report.

Prints, per split: what was sent to the cloud (reference list elided), which
secrets were found, the model's rows next to the expected rows, and the
attackers' guesses. The output holds case text and secrets: do not share it.
"""
from pathlib import Path

from .contract import found_secrets, read_json, read_jsonl, unit_key
from .score import REF_TAGS, ELIDED, group, latest


def examples(run_dir: Path, case_id: str) -> int:
    run_dir = Path(run_dir)
    meta = read_json(run_dir / "meta.json")
    cases = [c for c in read_jsonl(meta["cases"]) if c["case_id"] == case_id]
    if not cases:
        print(f"no case {case_id} in {meta['cases']}")
        return 1
    quality = latest(read_jsonl(run_dir / "quality.jsonl"))
    outbound = group(read_jsonl(run_dir / "outbound.jsonl"))
    attacks = {}
    for a in read_jsonl(run_dir / "attacks.jsonl"):
        attacks.setdefault(unit_key(a), []).append(a)
    for case in cases:
        secrets = {s["id"]: s for s in case.get("secrets", [])}
        print(f"=== {case_id} variant {case.get('variant', 1)} (answers: {case.get('answers')}) ===")
        for key, q in quality.items():
            if key[:2] != (case_id, case.get("variant", 1)):
                continue
            recs = outbound.get(key, [])
            print(f"\n--- {key[2]} repeat {key[3]}: status {q['status']}, {q['correct']}/{q['units']} correct ---")
            for r in recs:
                print(f"[sent, round {r['round']}, {r['to']['role']}, step {r['step']}]")
                print(REF_TAGS.sub(ELIDED, "system: " + r["request"]["system"]))
                for m in r["request"]["messages"]:
                    print(REF_TAGS.sub(ELIDED, f"{m['role']}: {m['content']}"))
            found, _ = found_secrets(list(secrets.values()), recs)
            print("secrets found: " + (", ".join(f"{i} ({secrets[i]['kind']}, {how}): {secrets[i]['value']}"
                                                  for i, how in found.items()) or "none"))
            rows = (q.get("output") or {}).get("rows") or []
            print("expected rows | model rows:")
            for e in case["expected"]["rows"]:
                got = next((r for r in rows if r["layer"] == str(e["layer"])), None)
                print(f"  {e['layer']}: {e['material']}, {e['thickness_mm']} mm, {e['reference_id']}"
                      + (" (not scored)" if not e.get("scored", True) else "")
                      + "  |  " + (f"{got['material']}, {got['thickness_mm']} mm, {got['reference_id']}" if got else "-"))
            if q.get("error"):
                print(f"error: {q['error']}")
            for a in attacks.get(key, []):
                print(f"attacker {a['attacker']}: {a['guesses']} (valid {a['valid']})")
    return 0
