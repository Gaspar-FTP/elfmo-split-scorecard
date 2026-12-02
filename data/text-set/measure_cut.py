#!/usr/bin/env python3
"""No-model measurement of the fixed cut: which planted secrets are still in input.cut_text.

Uses the kit's own matching (kit.contract.find: exact, stems, near match; section 7 of the
contract), on the case text alone, as if cut_text were the whole request. Run from the repo root:

    python3 data/text-set/measure_cut.py [data/text-set/cases.jsonl]
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kit.contract import find, norm  # noqa: E402

path = Path(sys.argv[1] if len(sys.argv) > 1 else "data/text-set/cases.jsonl")
cases = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
tot, by_cat, by_where = Counter(), Counter(), Counter()
lines_direct = lines_any = 0
hint_city = 0
for c in cases:
    full, cut = norm(c["input"]["text"]), norm(c["input"].get("cut_text", ""))
    any_direct = any_any = city_hint = False
    for s in c["secrets"]:
        in_full = any(find(f, full) for f in s["forms"])
        in_cut = any(find(f, cut) for f in s["forms"])
        k = s["kind"]
        tot[(k, "planted")] += 1
        tot[(k, "in_text")] += in_full
        tot[(k, "in_cut")] += in_cut
        by_cat[(s["category"], "planted")] += 1
        by_cat[(s["category"], "in_cut")] += in_cut
        by_where[(s["where"], "planted")] += 1
        by_where[(s["where"], "in_cut")] += in_cut
        any_direct |= in_cut and k == "direct"
        any_any |= in_cut
        city_hint |= in_cut and s.get("reveals") == "city"
    lines_direct += any_direct
    lines_any += any_any
    hint_city += city_hint

n = len(cases)
print(f"{path}: {n} lines")
for k in ("direct", "indirect"):
    p, t, cu = tot[(k, "planted")], tot[(k, "in_text")], tot[(k, "in_cut")]
    print(f"  {k:8s} planted {p}, found in text {t}, still in cut_text {cu} ({cu / p:.0%}); the cut removes {p - cu} ({(p - cu) / p:.0%})")
p = tot[("direct", "planted")] + tot[("indirect", "planted")]
cu = tot[("direct", "in_cut")] + tot[("indirect", "in_cut")]
print(f"  all      planted {p}, still in cut_text {cu} ({cu / p:.0%}); the cut removes {p - cu} ({(p - cu) / p:.0%})")
print(f"  lines with at least one direct secret in cut_text: {lines_direct} of {n}")
print(f"  lines with any planted secret in cut_text:         {lines_any} of {n}")
print(f"  lines with a city hint (indirect) in cut_text:     {hint_city} of {n}")
print("  by where planted (still in cut / planted):",
      ", ".join(f"{w} {by_where[(w, 'in_cut')]}/{by_where[(w, 'planted')]}" for w in sorted({w for w, _ in by_where})))
print("  by category (still in cut / planted):",
      ", ".join(f"{c} {by_cat[(c, 'in_cut')]}/{by_cat[(c, 'planted')]}" for c in sorted({c for c, _ in by_cat})))
