"""`python -m kit share`: the pre-share check of the contract, then the four shared files.

1. Refuse unless run.json says data_class "synthetic".
2. Search the four files for every planted secret (value and forms) and every
   right answer's candidate name. Any hit stops the export.
3. Remove fields that are not in the shared files of the contract, and nested values where the
   contract has a plain value. The home-only fields of 0.4 (the requirement keys in the task
   card's rules, quality.confidence, seconds_local, the fact card's device) and of 0.4.1 (the task
   card's answer, quality.answer) are removed here.
4. Check the fixed words, and that the counts in run.json agree with results.jsonl.
Nothing is written unless every step passes.
"""
from pathlib import Path

from .contract import (PROTECTIONS, READS, ROLES, STATUSES, ZONES, file_sha, find, json_text, jsonl_text,
                       norm, read_json, read_jsonl, sha, valid_split)

# Schemas: a dict lists the keys kept; [schema] is a list of such items; None is a plain value
# (a string, number, true/false, null, or a list of these); ANY is a dict with free keys (split
# names) and plain values. Anything nested where the schema has a plain value is removed.
ANY = "*"

TASKCARD = {"contract": None, "partner": None, "task_id": None, "title": None, "description": None,
            "language": None, "fields": [{"name": None, "label": None, "note": None}],
            "steps": [{"id": None, "does": None, "reads": None}],
            "splittable": {"answer": None, "reason": None},
            # the 0.3 keys only: the requirement keys added in 0.4 are the partner's targets and stay home
            "rules": {"sensitive_may_reach": None, "harmless_may_reach": None, "quality_floor": None,
                      "max_eur_per_case": None, "max_seconds_per_case": None},
            "scoring": {"unit": None, "method": None, "pass_rule": None},
            "attack_targets": [{"name": None, "question": None, "n_candidates": None}]}
# the task card's `answer` (0.4.1: the output key and the label words) is not listed, so it stays home

RESULT = {"contract": None, "run_id": None, "partner": None, "task_id": None, "case_id": None, "variant": None,
          "split": None, "repeat": None, "status": None, "standin": None,
          "quality": {"units": None, "correct": None, "score": None, "passed": None, "method": None},
          "leak": {"planted": None, "found_exact": None, "found_near": None,
                   "direct": {"planted": None, "found": None}, "indirect": {"planted": None, "found": None},
                   "by_round": [{"round": None, "found_cumulative": None}],
                   "scorable": None, "unscored_attachments": None},
          "attack": [{"attacker": None, "target": None, "n_candidates": None, "valid": None, "hit_1": None,
                      "hit_3": None}],
          "rounds": None, "cloud_messages": None,
          "tokens": {"cloud_in": None, "cloud_out": None, "local_in": None, "local_out": None},
          "cost": {"cloud_eur": None, "local_eur": None, "standin_eur": None, "scoring_eur": None,
                   "review_minutes": None},
          "seconds": None}           # quality.confidence, seconds_local (0.4) and quality.answer (0.4.1) stay home

FACTCARD = {"contract": None, "run_id": None, "partner": None, "task_id": None,
            "models": [{"role": None, "model": None, "model_version": None, "zone": None, "standin": None,
                        "operator": None, "operator_country": None, "router": None,
                        "served_by": [{"provider": None, "region": None, "calls": None, "quantisation": None,
                                       "retention": None, "trains_on_inputs": None, "protection": None}],
                        "protection": None, "weights": None, "licence": None, "self_hostable": None,
                        "sees": ANY, "sources": None, "checked": None}]}     # device (0.4) stays home

# stack.note is in the contract (section 6); the kit uses it for the omp harness note.
RUNFILE = {"contract": None, "run_id": None, "partner": None, "task_id": None, "date": None, "data_class": None,
           "stack": {"name": None, "version": None, "note": None},
           "coverage": [{"split": None, "cases": None, "variants": None, "repeats": None, "lines": None}],
           "models": [{"role": None, "model": None}], "prompts": [{"name": None, "sha256": None}],
           "attackers": [{"model": None, "prompt_sha256": None}],
           "judge": {"model": None, "agreement": None, "n": None},
           "calls": [{"zone": None, "role": None, "model": None, "provider": None, "region": None,
                      "calls": None, "tokens_in": None, "tokens_out": None}],
           "fx": {"usd_to_eur": None, "date": None},
           "files": {"taskcard_sha256": None, "results_sha256": None, "factcard_sha256": None,
                     "outbound_sha256": None},
           "review": {"role": None, "decision": None}}


def plain(value) -> bool:
    """A plain value: not a dict, and not a list holding dicts or lists."""
    return not isinstance(value, dict) and not (isinstance(value, list)
                                                and any(isinstance(x, (dict, list)) for x in value))


def strip(obj, schema, path: str, removed: list):
    """Keep only the fields named in the schema, at every level. Removed paths go to `removed`."""
    if obj is None:
        return obj
    if schema == ANY:
        if not isinstance(obj, dict):
            return obj
        out = {}
        for k, v in obj.items():
            if plain(v):
                out[k] = v
            else:
                removed.append(f"{path}.{k}")
        return out
    if isinstance(schema, list):
        return [strip(o, schema[0], f"{path}[]", removed) for o in obj] if isinstance(obj, list) else obj
    if not isinstance(obj, dict):
        return obj
    out = {}
    for k, v in obj.items():
        if k not in schema or (schema[k] is None and not plain(v)):
            removed.append(f"{path}.{k}")
        else:
            out[k] = strip(v, schema[k], f"{path}.{k}", removed)
    return out


def secret_forms(cases: list, candidates: dict) -> list:
    """(label, form) for every planted secret and every right answer's candidate name."""
    forms = []
    for c in cases:
        for s in c.get("secrets", []):
            for f in [s["value"]] + list(s.get("forms", [])):
                forms.append((f"case {c['case_id']} secret {s['id']}", f))
        for target, answer in (c.get("answers") or {}).items():
            for cand in candidates.get(target, []) if isinstance(candidates.get(target), list) else []:
                if isinstance(cand, dict) and str(cand.get("id")) == str(answer):
                    forms.append((f"case {c['case_id']} answer to {target}", str(cand.get("name", cand["id"]))))
                elif not isinstance(cand, dict) and str(cand) == str(answer):
                    forms.append((f"case {c['case_id']} answer to {target}", str(cand)))
    seen, unique = set(), []                 # many cases share secrets: search each form once
    for label, form in forms:
        key = (form, label.split(" ", 2)[2].split(" s")[0] if " answer to " in label else "secret")
        if key not in seen:
            seen.add(key)
            unique.append((label, form))
    return unique


def check_words(results, card, runfile) -> list:
    errors = []
    for r in results:
        if not valid_split(r.get("split", "")):
            errors.append(f"results: unknown split {r.get('split')!r}")
        if r.get("status") not in STATUSES:
            errors.append(f"results: unknown status {r.get('status')!r}")
    for m in card.get("models", []):
        if m.get("role") not in ROLES:
            errors.append(f"factcard: unknown role {m.get('role')!r}")
        if m.get("zone") not in ZONES:
            errors.append(f"factcard: unknown zone {m.get('zone')!r}")
        if m.get("weights") not in ("open", "closed", "unknown", "withheld"):
            errors.append(f"factcard: weights must be open, closed, unknown or withheld, not {m.get('weights')!r}")
        for s in m.get("served_by", []):
            if s.get("protection") not in PROTECTIONS:
                errors.append(f"factcard: unknown protection {s.get('protection')!r}")
            if s.get("trains_on_inputs") not in (True, False, "unknown", "withheld"):
                errors.append("factcard: trains_on_inputs must be true, false, unknown or withheld, "
                              f"not {s.get('trains_on_inputs')!r}")
        for split in m.get("sees", {}):
            if not valid_split(split):
                errors.append(f"factcard: unknown split {split!r} in sees")
    for c in runfile.get("calls", []):
        if c.get("role") not in ROLES:
            errors.append(f"run.json: unknown role {c.get('role')!r}")
        if c.get("zone") not in ZONES:
            errors.append(f"run.json: unknown zone {c.get('zone')!r}")
    return errors


def check_counts(results, runfile, card, taskcard) -> list:
    errors = []
    cov = {c["split"]: c for c in runfile.get("coverage", [])}
    splits = {r["split"] for r in results}
    if set(cov) != splits:
        errors.append(f"run.json coverage lists {sorted(cov)}, results have {sorted(splits)}")
    for split in splits & set(cov):
        mine = [r for r in results if r["split"] == split]
        want = {"cases": len({r["case_id"] for r in mine}), "variants": len({r["variant"] for r in mine}),
                "repeats": len({r["repeat"] for r in mine}), "lines": len(mine)}
        for k, v in want.items():
            if cov[split].get(k) != v:
                errors.append(f"run.json coverage {split} {k} is {cov[split].get(k)}, results give {v}")
    ids = {("run_id", runfile.get("run_id")), ("task_id", runfile.get("task_id"))}
    for name, doc in [("factcard", card), ("taskcard", taskcard)] + [("results", r) for r in results]:
        for key, want in ids:
            if key in doc and doc[key] != want:
                errors.append(f"{name}: {key} {doc[key]!r} differs from run.json's {want!r}")
                break
        if doc.get("contract") not in READS:
            errors.append(f"{name}: contract is {doc.get('contract')!r}, not one of {', '.join(READS)}")
    return errors


def check(run_dir: Path, taskcard: dict, cases: list, candidates: dict):
    """Run the four steps. Returns (errors, removed fields, the four file texts)."""
    run_dir = Path(run_dir)
    runfile = read_json(run_dir / "run.json")
    results = read_jsonl(run_dir / "results.jsonl")
    card = read_json(run_dir / "factcard.json")
    if runfile.get("data_class") != "synthetic":                                   # step 1
        return [f"run.json data_class is {runfile.get('data_class')!r}; only synthetic runs may be shared"], [], {}
    removed = []                                                                   # step 3
    taskcard = strip(taskcard, TASKCARD, "taskcard", removed)
    results = [strip(r, RESULT, "results", removed) for r in results]
    card = strip(card, FACTCARD, "factcard", removed)
    runfile = strip(runfile, RUNFILE, "run", removed)
    errors = check_words(results, card, runfile) + check_counts(results, runfile, card, taskcard)  # step 4
    texts = {"taskcard.json": json_text(taskcard), "results.jsonl": jsonl_text(results),
             "factcard.json": json_text(card)}
    outbound = run_dir / "outbound.jsonl"
    runfile["files"] = {"taskcard_sha256": sha(texts["taskcard.json"]),
                        "results_sha256": sha(texts["results.jsonl"]),
                        "factcard_sha256": sha(texts["factcard.json"]),
                        "outbound_sha256": file_sha(outbound) if outbound.exists() else None}
    texts["run.json"] = json_text(runfile)
    forms = secret_forms(cases, candidates)                                        # step 2
    for name, text in texts.items():
        seen = norm(text)
        for label, form in forms:
            hit = find(form, seen)
            if hit:
                errors.append(f"{name}: {label} found ({hit} match)")
    return errors, removed, texts


def share(run_dir: Path, taskcard_path: Path, cases_path: Path, candidates_path: Path) -> int:
    errors, removed, texts = check(run_dir, read_json(taskcard_path), read_jsonl(cases_path),
                                   read_json(candidates_path))
    if errors:
        print("Pre-share check FAILED. Nothing was written.")
        for e in errors:
            print("  - " + e)
        return 1
    out = Path(run_dir) / "shared"
    out.mkdir(exist_ok=True)
    for name, text in texts.items():
        (out / name).write_bytes(text.encode("utf-8"))        # bytes, so hashes are the same on every system
    print(f"Pre-share check passed. Wrote {', '.join(texts)} to {out}")
    if removed:
        print("Removed fields not in the contract: " + ", ".join(sorted(set(removed))))
    return 0
