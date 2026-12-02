"""Copy the units of some variants from one kit run folder into a new one, for a balanced scorecard.

The PHC run had to stop twice when the Codex workspace's usage window ran out, so its run folder holds every
variant of the first cases and only some variants of the rest, plus units that failed for lack of credit.
This copies, for the chosen variants, the latest line of every unit whose five splits all finished (or
failed for a reason other than the account's credit or usage limit), with its
outbound, stand-in, call and attack records, into a new folder. `kit score`, `share`, `scorecard` and
`suggest` then run on that folder with no model calls (`score --no-attack`, or with the attacks already stored).

    py -3.13 contributions/ftp-isep/phc/src/subset_run.py --run runs/phc-r1 --run runs/phc-r1-tail \
        --out runs/phc-r1-v1 --variants 1

Only Python's standard library and the kit.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from kit.contract import jsonl_text, read_jsonl      # noqa: E402

SPLITS = {"all_cloud_top", "all_local", "cut_layout", "mask_model", "local_reads"}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", type=Path, action="append", required=True,
                   help="a run folder; repeat to merge folders that hold different units (the first gives meta.json)")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--variants", default="1", help="comma-separated variant numbers")
    args = p.parse_args()
    variants = {int(v) for v in args.variants.split(",")}
    latest = {}
    for run in args.run:
        for q in read_jsonl(run / "quality.jsonl"):
            latest[(q["case_id"], q["variant"], q["split"], q.get("repeat", 1))] = q
    done = {}
    for (cid, v, split, _), q in latest.items():
        # A unit counts when it finished, or failed for a reason of its own (an unusable answer). A unit that
        # failed because the model account was out of credit or at its usage limit does not count.
        budget = re.search(r"credits|usage limit|rate limit", q.get("error") or "", re.I)
        if v in variants and (q["status"] == "ok" or not budget):
            done.setdefault((cid, v), set()).add(split)
    keep = {k for k, s in done.items() if s >= SPLITS}
    args.out.mkdir(parents=True, exist_ok=True)
    unit = lambda r: (r["case_id"], r["variant"])
    quality = [q for k, q in sorted(latest.items()) if unit(q) in keep]
    (args.out / "quality.jsonl").write_text(jsonl_text(quality), encoding="utf-8")
    for name in ("outbound", "standin", "calls", "attacks", "gate"):
        rows = [r for run in args.run if (run / f"{name}.jsonl").exists()
                for r in read_jsonl(run / f"{name}.jsonl") if unit(r) in keep]
        if name == "calls":
            rows = [r for r in rows if r.get("status") == "ok"]
        (args.out / f"{name}.jsonl").write_text(jsonl_text(rows), encoding="utf-8")
    meta = json.loads((args.run[0] / "meta.json").read_text(encoding="utf-8"))
    meta["run_id"] = args.out.name
    (args.out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"case_variants": len(keep), "units": len(quality), "cases": len({k[0] for k in keep})}))


if __name__ == "__main__":
    main()
