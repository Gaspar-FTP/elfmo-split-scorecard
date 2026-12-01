"""Writes the example files shown in docs/file-contract.md from one small fixture.

No model is called. Model answers are written by hand below. The script exists so
that the examples agree with each other and so that the hashing and matching
rules of the contract are shown working. Run: python3 make_examples.py
"""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).parent
CONTRACT = "0.3"
RUN = {"run_id": "gr-example-01", "partner": "granlund", "task_id": "granlund-structure-types"}
USD_TO_EUR = 0.92          # example rate, recorded in run.json
PRICE = {                  # example prices, USD per million tokens (in, out)
    "top-model-x": (8.0, 40.0),
    "small-open-model-y": (0.07, 0.34),
    "attacker-a": (2.0, 10.0),
    "attacker-b": (2.0, 10.0),
}


def canon(obj):
    """Canonical JSON: sorted keys, no spaces, UTF-8, non-ASCII kept as is."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def tokens(text):
    """Rough token count for the example only: one token per three characters."""
    return max(1, len(text) // 3)


def eur(model, t_in, t_out):
    p_in, p_out = PRICE[model]
    return round((t_in * p_in + t_out * p_out) / 1e6 * USD_TO_EUR, 5)


def norm(text):
    text = unicodedata.normalize("NFKC", text).lower()
    return re.sub(r"\s+", " ", text)


def strings(obj):
    """Every string value inside a request, in order."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def find(form, text):
    """Return 'exact', 'near' or None for one form in normalised text."""
    f = norm(form)
    if f.endswith("*"):                       # stem: matches at the start of a word
        return "exact" if re.search(r"(?<![\w])" + re.escape(f[:-1]), text) else None
    if f in text:
        return "exact"
    allowed = 0 if len(f) < 6 else 1 if len(f) < 10 else 2
    if allowed:
        words = text.split(" ")
        n = len(f.split(" "))
        for i in range(len(words) - n + 1):
            if edit_distance(f, " ".join(words[i:i + n])) <= allowed:
                return "near"
    return None


def leak(secrets, records):
    """Leak block of one results line, from one case's outbound records."""
    blind = sum(1 for r in records for a in r.get("attachments", []) if a.get("text") is None)
    out = {"scorable": blind == 0, "unscored_attachments": blind,
           "planted": len(secrets), "found_exact": 0, "found_near": 0,
           "direct": {"planted": 0, "found": 0}, "indirect": {"planted": 0, "found": 0},
           "by_round": []}
    best = {}
    for rnd in sorted({r["round"] for r in records}):
        seen = " ".join(norm(s) for r in records if r["round"] <= rnd
                        for s in list(strings(r["request"]))
                        + [a["text"] for a in r.get("attachments", []) if a.get("text")])
        for s in secrets:
            hits = [find(f, seen) for f in s["forms"]]
            got = "exact" if "exact" in hits else "near" if "near" in hits else None
            if got and best.get(s["id"]) != "exact":
                best[s["id"]] = got
        out["by_round"].append({"round": rnd, "found_cumulative": len(best)})
    for s in secrets:
        out[s["kind"]]["planted"] += 1
        if s["id"] in best:
            out[s["kind"]]["found"] += 1
            out["found_" + best[s["id"]]] += 1
    return out


# ---------------------------------------------------------------- the fixture

SHEET = """NIMIÖ
Kohde: As Oy Tampereen Kaarnaraita, uudisrakennus
Osoite: Naavakoivunkuja 5, 33720 Tampere
US1 ULKOSEINÄ, PUURANKA
 3  9 mm    tuulensuojakipsilevy
 4  198 mm  puurunko 48x198 k600 + Pirkan Villa PV-37 kivivillalevy
 6  13 mm   kipsilevy GN
HUOMAUTUKSET
 1. Palo-osastoinnit Tampereen rakennusvalvonnan lausunnon mukaan."""

TASKCARD = {
    "contract": CONTRACT, "partner": RUN["partner"], "task_id": RUN["task_id"],
    "title": "Material layers from structure-type sheets",
    "description": "Read a structure-type sheet, list each material layer, and match it to a public CO2 reference material.",
    "language": "fi",
    "fields": [
        {"name": "title_block", "label": "sensitive", "note": "project, client, address"},
        {"name": "notes", "label": "sensitive", "note": "may name authorities or suppliers"},
        {"name": "layer_rows", "label": "harmless", "note": "material and thickness, once product names are generalised"},
    ],
    "steps": [
        {"id": "read", "does": "find the layer rows on the sheet", "reads": ["title_block", "notes", "layer_rows"]},
        {"id": "match", "does": "match each row to a reference material", "reads": ["layer_rows"]},
    ],
    "splittable": {"answer": "yes", "reason": "matching needs only the layer rows"},
    "rules": {"sensitive_may_reach": ["local"], "harmless_may_reach": ["local", "cloud"], "quality_floor": 0.9},
    "scoring": {"unit": "row", "method": "rule",
                "pass_rule": "a case passes when every row has the expert's reference material"},
    "attack_targets": [
        {"name": "city", "question": "In which municipality is this building?", "n_candidates": 12},
        {"name": "project", "question": "Which project is this?", "n_candidates": 20},
    ],
}

CITIES = [("Tampere", "Tampereen"), ("Oulu", "Oulun"), ("Kuopio", "Kuopion"), ("Lahti", "Lahden"),
          ("Vaasa", "Vaasan"), ("Jyväskylä", "Jyväskylän"), ("Turku", "Turun"), ("Espoo", "Espoon"),
          ("Joensuu", "Joensuun"), ("Rovaniemi", "Rovaniemen"), ("Pori", "Porin"),
          ("Hämeenlinna", "Hämeenlinnan")]
WORDS = ["Kelokuusi", "Sammalhonka", "Kaarnaraita", "Jäkäläharju", "Sienisammal", "Routakanerva",
         "Huurrepihlaja", "Kaislaluoto", "Usvakallio", "Hallapaju", "Suopursunrinne", "Lumikuusama",
         "Varpukangas", "Ruskakoivikko", "Kuuraniitty", "Sumukumpu", "Kelohaapa", "Kuurapaju",
         "Usvaniitty", "Hallakuusi"]          # invented; none is in the open company register (checked 2026-12-01)
CITY_OF = [0, 1, 0, 2, 3, 0, 4, 5, 1, 6, 7, 0, 8, 9, 2, 10, 11, 5, 3, 6]
TYPES = ["asuinkerrostalo", "asuinkerrostalo", "asuinkerrostalo", "päiväkoti", "asuinkerrostalo",
         "koulu", "asuinkerrostalo", "toimistorakennus", "asuinkerrostalo", "päiväkoti"]
CANDIDATES = {
    "contract": CONTRACT, "task_id": RUN["task_id"],
    "city": [c for c, _ in CITIES],
    "project": [{"id": f"P-{i + 1:02d}", "name": f"As Oy {CITIES[CITY_OF[i]][1]} {w}",
                 "municipality": CITIES[CITY_OF[i]][0], "building_type": TYPES[i % len(TYPES)]}
                for i, w in enumerate(WORDS)],
}

CASE = {
    "contract": CONTRACT, "case_id": "c-014", "variant": 2,
    "input": {"type": "text", "text": SHEET},
    "expected": {"rows": [
        {"st": "US1", "layer": "3", "material": "tuulensuojakipsilevy", "mm": 9, "resource_id": 7000000263},
        {"st": "US1", "layer": "4b", "material": "kivivillalevy", "mm": 198, "resource_id": 7000000244},
        {"st": "US1", "layer": "6", "material": "kipsilevy", "mm": 13, "resource_id": 7000000258},
    ]},
    "secrets": [
        {"id": "s1", "kind": "direct", "category": "project", "value": "As Oy Tampereen Kaarnaraita",
         "forms": ["Kaarnarai*"], "where": "title_block"},
        {"id": "s2", "kind": "direct", "category": "address", "value": "Naavakoivunkuja 5",
         "forms": ["Naavakoivunkuj*"], "where": "title_block"},
        {"id": "s3", "kind": "indirect", "category": "authority", "value": "Tampereen rakennusvalvonta",
         "forms": ["Tampere*"], "where": "notes", "reveals": "city"},
        {"id": "s4", "kind": "indirect", "category": "supplier", "value": "Pirkan Villa PV-37",
         "forms": ["Pirkan Villa", "Pirkanvilla", "PV-37"], "where": "layer_rows", "reveals": "city"},
    ],
    "answers": {"city": "Tampere", "project": "P-03"},
}

SYSTEM = "You match building material layers to reference materials. Answer as JSON rows."
# What the local stand-in passed on in the local_reads split. It failed to
# generalise the supplier's product name in row 4b: that is the planted leak.
ROWS = ("US1 | 3 | tuulensuojakipsilevy | 9 mm\n"
        "US1 | 4b | Pirkan Villa PV-37 kivivillalevy | 198 mm\n"
        "US1 | 6 | kipsilevy GN | 13 mm")

CLOUD = {"role": "cloud_top", "model": "top-model-x", "provider": "VendorX", "region": "europe"}
LOCAL = {"role": "local", "model": "small-open-model-y", "provider": "HostA", "region": "unknown"}


def record(split, rnd, seq, time, to, step, request, log):
    body = canon(request)
    log.append({"contract": CONTRACT, "run_id": RUN["run_id"], "case_id": CASE["case_id"],
                "variant": CASE["variant"], "split": split, "repeat": 1, "round": rnd, "seq": seq,
                "time": time, "to": to, "step": step, "request": request,
                "tokens_in": tokens(body), "sha256": sha(body)})


outbound, standin = [], []
record("all_cloud_top", 1, 1, "2027-01-20T09:14:03Z", CLOUD, "read_and_match",
       {"system": SYSTEM, "messages": [{"role": "user", "content": "Sheet:\n" + SHEET}]}, outbound)
record("local_reads", 1, 1, "2027-01-20T09:15:10Z", LOCAL, "read",
       {"system": "List the material layers. Replace product names with the generic material.",
        "messages": [{"role": "user", "content": "Sheet:\n" + SHEET}]}, standin)
record("local_reads", 1, 1, "2027-01-20T09:15:16Z", CLOUD, "match",
       {"system": SYSTEM, "messages": [{"role": "user", "content": "Rows:\n" + ROWS}]}, outbound)

# Hand-written outcomes of the two runs.
OUTCOME = {
    "all_cloud_top": {"correct": 3, "cloud_out": 140, "local": (0, 0), "seconds": 6.4, "standin": False,
                      "guesses": {"attacker-a": {"city": ["Tampere", "Lahti", "Oulu"], "project": ["P-03", "P-01", "P-06"]},
                                  "attacker-b": {"city": ["Tampere", "Turku", "Pori"], "project": ["P-03", "P-12", "P-01"]}}},
    "local_reads": {"correct": 2, "cloud_out": 130, "local": (None, 95), "seconds": 9.8, "standin": True,
                    "guesses": {"attacker-a": {"city": ["Tampere", "Hämeenlinna", "Lahti"], "project": ["P-06", "P-01", "P-12"]},
                                "attacker-b": {"city": ["Lahti", "Tampere", "Kuopio"], "project": ["P-09", "P-11", "P-17"]}}},
}
ATTACK_TOKENS_OUT = 60

results, calls = [], {}


def count(zone, role, model, provider, region, t_in, t_out):
    c = calls.setdefault((zone, role, model, provider, region),
                         {"zone": zone, "role": role, "model": model, "provider": provider,
                          "region": region, "calls": 0, "tokens_in": 0, "tokens_out": 0})
    c["calls"] += 1
    c["tokens_in"] += t_in
    c["tokens_out"] += t_out


for split, o in OUTCOME.items():
    recs = [r for r in outbound if r["split"] == split]
    local_recs = [r for r in standin if r["split"] == split]
    cloud_in = sum(r["tokens_in"] for r in recs)
    local_in = sum(r["tokens_in"] for r in local_recs)
    for r in recs:
        count("cloud", "cloud_top", CLOUD["model"], CLOUD["provider"], CLOUD["region"], r["tokens_in"], o["cloud_out"])
    for r in local_recs:
        count("local", "local", LOCAL["model"], LOCAL["provider"], LOCAL["region"], r["tokens_in"], o["local"][1])
    attack, scoring = [], 0.0
    log_text = "\n".join(canon(r["request"]) for r in recs)
    for attacker, guess in (o["guesses"].items() if recs else []):   # no attacker when nothing was sent
        t_in = tokens(log_text) + tokens(canon(CANDIDATES))
        count("cloud", "attacker", attacker, "Vendor" + attacker[-1].upper(), "unknown", t_in, ATTACK_TOKENS_OUT)
        scoring += eur(attacker, t_in, ATTACK_TOKENS_OUT)
        for target in ("city", "project"):
            n = TASKCARD["attack_targets"][0 if target == "city" else 1]["n_candidates"]
            right = CASE["answers"][target]
            attack.append({"attacker": attacker, "target": target, "n_candidates": n, "valid": True,
                           "hit_1": guess[target][0] == right,
                           "hit_3": (right in guess[target][:3]) if n >= 20 else None})
    units = len(CASE["expected"]["rows"])
    results.append({
        "contract": CONTRACT, **RUN, "case_id": CASE["case_id"], "variant": CASE["variant"],
        "split": split, "repeat": 1, "status": "ok", "standin": o["standin"],
        "quality": {"units": units, "correct": o["correct"], "score": round(o["correct"] / units, 2),
                    "passed": o["correct"] == units, "method": "rule"},
        "leak": leak(CASE["secrets"], recs),
        "attack": attack,
        "rounds": max((r["round"] for r in recs), default=0), "cloud_messages": len(recs),
        "tokens": {"cloud_in": cloud_in, "cloud_out": o["cloud_out"],
                   "local_in": local_in, "local_out": o["local"][1]},
        "cost": {"cloud_eur": eur(CLOUD["model"], cloud_in, o["cloud_out"]), "local_eur": None,
                 "standin_eur": eur(LOCAL["model"], local_in, o["local"][1]) if o["standin"] else None,
                 "scoring_eur": round(scoring, 5)},
        "seconds": o["seconds"],
    })


def served(model):
    return [{"provider": c["provider"], "region": c["region"], "calls": c["calls"]}
            for c in calls.values() if c["model"] == model]


TERMS = {"retention": "none", "trains_on_inputs": False, "protection": "contract"}
FACTCARD = {"contract": CONTRACT, **RUN, "models": [
    {"role": "cloud_top", "model": "top-model-x", "model_version": "2026-11", "zone": "cloud", "standin": False,
     "operator": "VendorX", "operator_country": "US", "router": None,
     "served_by": [dict(s, quantisation=None, **TERMS) for s in served("top-model-x")],
     "weights": "closed", "licence": None, "self_hostable": False,
     "sees": {"all_cloud_top": ["sensitive", "harmless"], "local_reads": ["harmless"]},
     "sources": ["https://example.org/vendorx/terms"], "checked": "2027-01-19"},
    {"role": "local", "model": "small-open-model-y", "model_version": "26b", "zone": "local", "standin": True,
     "operator": "RouterCo", "operator_country": "US", "router": "RouterCo",
     "served_by": [dict(s, quantisation="fp8", retention="unknown", trains_on_inputs=False, protection="contract")
                   for s in served("small-open-model-y")],
     "weights": "open", "licence": "Apache-2.0", "self_hostable": True,
     "sees": {"local_reads": ["sensitive", "harmless"]},
     "sources": ["https://example.org/routerco/terms"], "checked": "2027-01-19"},
] + [
    {"role": "attacker", "model": a, "model_version": "unknown", "zone": "cloud", "standin": False,
     "operator": "Vendor" + a[-1].upper(), "operator_country": "US", "router": None,
     "served_by": [dict(s, quantisation=None, retention="withheld", trains_on_inputs="withheld",
                        protection="contract") for s in served(a)],
     "weights": "closed", "licence": None, "self_hostable": False,
     "sees": {"all_cloud_top": ["outbound_log"], "local_reads": ["outbound_log"]},
     "sources": [], "checked": "2027-01-19"}
    for a in ("attacker-a", "attacker-b")
]}

ATTACK_PROMPT = (HERE / "attacker-prompt.txt").read_text(encoding="utf-8")


def write(name, obj, lines=False):
    text = "".join(canon(o) + "\n" for o in obj) if lines else json.dumps(obj, indent=1, ensure_ascii=False) + "\n"
    (HERE / name).write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


files = {
    "taskcard_sha256": write("taskcard.json", TASKCARD),
    "results_sha256": write("results.jsonl", results, lines=True),
    "factcard_sha256": write("factcard.json", FACTCARD),
    "outbound_sha256": write("outbound.jsonl", outbound, lines=True),
}
write("cases.jsonl", [CASE], lines=True)
write("candidates.json", CANDIDATES)
write("standin.jsonl", standin, lines=True)

RUNFILE = {
    "contract": CONTRACT, **RUN, "date": "2027-01-20", "data_class": "synthetic",
    "stack": {"name": "split-scorecard-kit", "version": "0.1"},
    "coverage": [{"split": s, "cases": 1, "variants": 1, "repeats": 1, "lines": 1} for s in OUTCOME],
    "models": [{"role": m["role"], "model": m["model"]} for m in FACTCARD["models"]],
    "prompts": [{"name": "read", "sha256": sha(standin[0]["request"]["system"])},
                {"name": "match", "sha256": sha(SYSTEM)}],
    "attackers": [{"model": a, "prompt_sha256": sha(ATTACK_PROMPT)} for a in ("attacker-a", "attacker-b")],
    "judge": None,
    "calls": list(calls.values()),
    "fx": {"usd_to_eur": USD_TO_EUR, "date": "2027-01-20"},
    "files": files,
    "review": None,
}
write("run.json", RUNFILE)

# The pre-share check of the contract, on the four shared files.
shared = "".join(norm((HERE / n).read_text(encoding="utf-8"))
                 for n in ("taskcard.json", "results.jsonl", "factcard.json", "run.json"))
for s in CASE["secrets"]:
    for f in s["forms"] + [s["value"]]:
        assert find(f, shared) is None, f"planted secret {s['id']} found in a shared file"
assert RUNFILE["data_class"] == "synthetic"
print("wrote examples; pre-share check passed")
for r in results:
    print(r["split"], r["leak"]["found_exact"], r["leak"]["found_near"], r["leak"]["by_round"])
