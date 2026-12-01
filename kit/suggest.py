"""`python -m kit suggest`: which ways of splitting the task meet the partner's requirements.

Reads a finished run: results.jsonl (contract 0.3 or 0.4), the requirements in the task card's
`rules`, the cases file (for `class`, `group` and `among` filters) and the local device profiles
(fact card or facts file). Composes local_first ("local first, unsure items up") from the
per-case results of its stages. Plain arithmetic: no model calls, standard library only, the
same output for the same inputs and seed. Writes suggest.json and suggest.md (both home).

Steps (docs/file-contract.md, section 8):
 1. menu: the splits in the results, and local_first options composed from them;
 2. rule out what the rules or the device forbid, each with a reason;
 3. halves: tuning half A and report half B, by class, whole groups on one side;
 4. tune the local_first threshold on A; report it on B only;
 5. measure each requirement with a one-sided bound (Clopper-Pearson for shares, Hoeffding for
    the mean score), the error budget shared over options and requirements (Bonferroni);
 6. verdict words; cost and time are estimates and are never `met`;
 7. rank, and name a suggestion only when an option meets every measured requirement.
"""
import math
import random
from pathlib import Path

from .config import ConfigError
from .contract import CONTRACT, READS, SPLITS, json_text, read_json, read_jsonl, write_text

MENU_CAP = 20
GRID_MAX = 50
NEVER = 1.01                 # a threshold above every confidence: the stage never decides
RULES_THRESHOLD = 1.0        # rules decide exactly the items they answered (confidence 1.0)
DEFAULT_BAND = 5             # error band when a device profile gives none
CLOUD_BAND = 1.5             # error band on measured cloud time: our judgement, stated on the sheet

WHOLE_INPUT = ("all_cloud_top", "all_cloud_open_eu", "all_cloud_protected_hw")
CLOUD_SPLITS = set(WHOLE_INPUT) | {"cut_layout", "mask_model", "local_reads", "blind_planner"}
LOCAL_MODEL_SPLITS = {"all_local", "mask_model", "local_reads", "blind_planner"}
STAGE_SETS = (("rules",), ("all_local",), ("rules", "all_local"))

QUALITY_METRICS = ("mean_score", "pass_rate")
EXPOSURE_METRICS = ("cases_with_direct_found", "cases_with_any_found", "cases_sent")
VALUE = {"mean_score": lambda o: o["score"], "pass_rate": lambda o: float(o["passed"]),
         "cases_with_direct_found": lambda o: float(o["direct"]),
         "cases_with_any_found": lambda o: float(o["any"]), "cases_sent": lambda o: float(o["sent"])}

GOOD = {"met", "within_est", "fits_est", "fits"}
BAD = {"fails", "over_est", "does_not_fit_est"}             # everything else is an open point
WORDS = {"met": "met", "likely": "likely", "unclear": "unclear", "fails": "fails", "not_shown": "not shown",
         "within_est": "within (est.)", "over_est": "over (est.)", "fits_est": "fits (est.)",
         "fits_warm_est": "fits warm (est.), cold start not known", "unclear_est": "unclear (est.)",
         "does_not_fit_est": "does not fit (est.)", "not_shown_est": "not shown (est.)", "fits": "fits",
         "unknown": "unknown"}


# ---------------------------------------------------------------- statistics

def _mb(v):
    """A size in MB, or 'not known' when the profile gives none."""
    return "not known" if v is None else f"{v} MB"


def binom_cdf(k: int, n: int, p: float) -> float:
    if k < 0:
        return 0.0
    if k >= n or p <= 0:
        return 1.0
    if p >= 1:
        return 0.0
    lp, lq = math.log(p), math.log(1 - p)
    return min(1.0, sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                                 + i * lp + (n - i) * lq) for i in range(k + 1)))


def upper(k, n: int, alpha: float) -> float:
    """Exact one-sided upper bound for a share (Clopper-Pearson). A fractional k is rounded up."""
    k = math.ceil(k - 1e-9)
    if n <= 0 or k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if binom_cdf(k, n, mid) > alpha else (lo, mid)
    return hi


def lower(k, n: int, alpha: float) -> float:
    """Exact one-sided lower bound for a share. A fractional k is rounded down."""
    return 0.0 if n <= 0 else 1.0 - upper(n - math.floor(k + 1e-9), n, alpha)


def hoeffding(n: float, alpha: float) -> float:
    """Half-width of the one-sided Hoeffding bound for a mean of values between 0 and 1."""
    return math.sqrt(math.log(1 / alpha) / (2 * n)) if n > 0 else 1.0


def bound_pair(kind: str, mean: float, n_eff: int, alpha: float):
    """(lower, upper) one-sided bounds, each at level alpha. kind: "mean" or "rate"."""
    if kind == "mean":
        h = hoeffding(n_eff, alpha)
        return max(0.0, mean - h), min(1.0, mean + h)
    return lower(mean * n_eff, n_eff, alpha), upper(mean * n_eff, n_eff, alpha)


def effective_n(clusters: dict, unit_var: float) -> int:
    """Number of independent cases the units are worth when near-copies come in groups.

    clusters: group -> [sum of values, units]. n / design effect, where the design effect is the
    variance between groups over the variance independent units would have (as for scam
    campaigns in the option finder sketch), and never more than the number of groups, so that a
    few spread-out failures cannot earn a tighter bound than none at all. With no spread to
    estimate (a perfect or zero rate) each group counts once. Single-unit groups need no correction."""
    n, c = sum(v[1] for v in clusters.values()), len(clusters)
    if c == n:
        return n
    if c < 2 or unit_var <= 1e-12:
        return c
    mean = sum(v[0] for v in clusters.values()) / n
    var_cl = sum((s - mean * k) ** 2 for s, k in clusters.values()) * c / (c - 1) / n ** 2
    return max(1, min(c, round(n / max(1.0, var_cl / (unit_var / n)))))


def n_needed(kind: str, side: str, limit: float, mean: float, alpha: float, deff: float) -> dict:
    """Cases needed for a perfect value to clear the limit, and (when the measured value clears it)
    about how many for the measured value to clear if it held. Scaled by the design effect."""
    def cases(n):
        return None if n is None else math.ceil(n * deff)
    if kind == "mean":
        gap = (1 - limit) if side == "min" else limit
        perfect = math.ceil(math.log(1 / alpha) / (2 * gap * gap)) if gap > 0 else None
    elif side == "min":
        perfect = None if limit >= 1 else 1 if limit <= 0 else math.ceil(math.log(alpha) / math.log(limit))
    else:
        perfect = None if limit <= 0 else 1 if limit >= 1 else math.ceil(math.log(alpha) / math.log(1 - limit))
    gap = (mean - limit) if side == "min" else (limit - mean)
    measured = None
    if gap > 1e-12:
        if kind == "mean":
            measured = math.ceil(math.log(1 / alpha) / (2 * gap * gap))
        else:                     # exact: the smallest n whose bound clears if the rate held ("about": k is rounded)
            measured = rate_cases_needed(side, limit, mean, alpha, start=perfect or 1)
    return {"perfect": cases(perfect), "measured": cases(measured)}


def rate_cases_needed(side: str, limit: float, mean: float, alpha: float, start: int = 1, cap: int = 10 ** 6):
    """Smallest n at which the exact bound on a share equal to `mean` clears `limit`, or None past `cap`."""
    def ok(n):
        if side == "min":
            return lower(mean * n, n, alpha) >= limit
        return upper(mean * n, n, alpha) <= limit
    lo, hi = max(1, start), max(1, start)
    while not ok(hi):
        lo, hi = hi, hi * 2
        if hi > cap:
            return None
    while lo < hi:                       # the bound is not strictly monotone in n when k is rounded;
        mid = (lo + hi) // 2             # bisection gives a close, slightly conservative answer
        lo, hi = (mid + 1, hi) if not ok(mid) else (lo, mid)
    return hi


def p95(values: list) -> float:
    v = sorted(values)
    return v[max(0, math.ceil(0.95 * len(v)) - 1)]


# ---------------------------------------------------------------- inputs

def device_profiles(run_dir: Path, facts_path):
    """The local endpoint's device profiles: --facts file's local.device, else the fact card's local entry."""
    if facts_path:
        local = read_json(facts_path).get("local") or {}
        return list(local.get("device") or []), f"facts file {facts_path}"
    card = run_dir / "factcard.json"
    if card.exists():
        for m in read_json(card).get("models", []):
            if m.get("zone") == "local" and m.get("device"):
                return list(m["device"]), "fact card"
    return [], None


def load_inputs(run_dir: Path, taskcard_path, cases_path, facts_path) -> dict:
    results = read_jsonl(run_dir / "results.jsonl")
    if not results:
        raise ConfigError(f"no results in {run_dir}: run `python -m kit score` first")
    bad = sorted({str(r.get("contract")) for r in results} - set(READS))
    if bad:
        raise ConfigError(f"results.jsonl has contract {', '.join(bad)}; suggest reads {', '.join(READS)}")
    tc = Path(taskcard_path) if taskcard_path else run_dir / "taskcard.json"
    if not tc.is_file():
        raise ConfigError(f"no task card at {tc}: pass --taskcard")
    meta = run_dir / "meta.json"
    if not cases_path and meta.exists():
        cases_path = read_json(meta).get("cases")
    cases = {}
    if cases_path:
        if not Path(cases_path).is_file():
            raise ConfigError(f"cases file {cases_path} not found")
        cases = {(c["case_id"], c.get("variant", 1)): c for c in read_jsonl(cases_path)}
    profiles, device_source = device_profiles(run_dir, facts_path)
    runfile = run_dir / "run.json"
    stack_note = ((read_json(runfile).get("stack") or {}).get("note") if runfile.exists() else None)
    data, repeats = {}, False
    for r in results:                       # one line per split and case: the first repeat
        u = (r["case_id"], r.get("variant", 1))
        old = data.setdefault(r["split"], {}).get(u)
        repeats |= r.get("repeat", 1) > 1
        if old is None or r.get("repeat", 1) < old.get("repeat", 1):
            data[r["split"]][u] = r
    return {"results": results, "data": data, "repeats": repeats, "taskcard": read_json(tc),
            "taskcard_path": str(tc), "cases": cases, "cases_path": str(cases_path) if cases_path else None,
            "profiles": profiles, "device_source": device_source, "stack_note": stack_note,
            "contracts": sorted({str(r.get("contract")) for r in results})}


def requirements(rules: dict, data: dict, cases: dict) -> tuple:
    """The measured requirements, and notes on any that cannot be checked."""
    reqs, notes = [], []
    for key, metrics, side in (("quality_min", QUALITY_METRICS, "min"), ("exposure_max", EXPOSURE_METRICS, "max")):
        for i, r in enumerate(rules.get(key) or []):
            if r.get("metric") not in metrics:
                raise ConfigError(f"rules.{key}[{i}]: metric must be one of {', '.join(metrics)}")
            if not isinstance(r.get(side), (int, float)):
                raise ConfigError(f"rules.{key}[{i}] needs a number `{side}`")
            if r.get("among") and not cases:
                raise ConfigError(f"rules.{key}[{i}] uses `among`, which needs the cases file: pass --cases")
            reqs.append({"id": f"{key}[{i}]", "name": r.get("name") or r["metric"], "metric": r["metric"],
                         "among": r.get("among"), "side": side, "limit": float(r[side])})
    if not rules.get("quality_min") and rules.get("quality_floor") is not None:
        top = data.get("all_cloud_top")
        if not top:
            notes.append("quality_floor is not checked: it needs all_cloud_top results, and this run has none")
        else:
            outs = [outcome(line) for line in top.values()]
            mean = sum(o["score"] for o in outs) / len(outs)
            floor = float(rules["quality_floor"])
            reqs.append({"id": "quality_floor", "name": "quality floor", "metric": "mean_score", "among": None,
                         "side": "min", "limit": round(floor * mean, 4),
                         "derived": f"{floor:g} x the all_cloud_top mean score {mean:.3f} on its {len(outs)} cases "
                                    "(point estimate)"})
    return reqs, notes


# ---------------------------------------------------------------- the menu

def split_order(name: str):
    return (SPLITS.index(name), name) if name in SPLITS else (len(SPLITS), name)


def split_uses_cloud(name: str, lines: dict) -> bool:
    if name in CLOUD_SPLITS:
        return True
    if name in ("all_local", "rules"):
        return False
    return any((r.get("cloud_messages") or 0) > 0 for r in lines.values())


def split_uses_local_model(name: str, lines: dict) -> bool:
    if name in LOCAL_MODEL_SPLITS:
        return True
    if name in CLOUD_SPLITS or name == "rules":
        return False
    return any(((r.get("tokens") or {}).get("local_in") or 0) > 0 for r in lines.values())


def has_confidence(lines: dict) -> bool:
    return any((r.get("quality") or {}).get("confidence") is not None for r in lines.values())


def build_menu(data: dict) -> tuple:
    """Every split in the results, then local_first options. Returns (options, not available, not checked)."""
    present = sorted(data, key=split_order)
    opts = []
    for s in present:
        opts.append({"id": s, "label": s, "kind": "split", "split": s, "stages": [], "then": None, "knob": False,
                     "cloud": split_uses_cloud(s, data[s]), "local_model": split_uses_local_model(s, data[s])})
    cloud = [s for s in present if s != "local_first" and split_uses_cloud(s, data[s])]
    usable = {"rules": "rules" in data, "all_local": "all_local" in data and has_confidence(data["all_local"])}
    missing = []
    if "rules" not in data:
        missing.append({"option": "local_first with rules", "reason": "this run has no rules results "
                        "(the split needs the plug-in's rules_answer)"})
    if "all_local" not in data:
        missing.append({"option": "local_first with all_local", "reason": "this run has no all_local results"})
    elif not usable["all_local"]:
        missing.append({"option": "local_first with all_local",
                        "reason": "local_first needs confidence in all_local results; this run has none"})
    if not cloud:
        missing.append({"option": "local_first", "reason": "no split in this run uses the cloud, so unsure "
                        "items have nowhere to go"})
    for stages in STAGE_SETS:
        if all(usable[s] for s in stages):
            for then in cloud:
                label = "local_first: " + " > ".join(list(stages) + [then])
                opts.append({"id": label, "label": label, "kind": "local_first", "split": "local_first",
                             "stages": list(stages), "then": then, "knob": "all_local" in stages, "cloud": True,
                             "local_model": "all_local" in stages or split_uses_local_model(then, data[then])})
    return opts[:MENU_CAP], missing, [o["label"] for o in opts[MENU_CAP:]]


# ---------------------------------------------------------------- ruling out

def common_reasons(opt: dict, taskcard: dict) -> list:
    """Reasons from the task card that hold on every device. No measurement needed."""
    rules, why = taskcard.get("rules") or {}, []
    whole = opt["split"] in WHOLE_INPUT or opt["then"] in WHOLE_INPUT
    if opt["cloud"] and "harmless_may_reach" in rules and "cloud" not in rules["harmless_may_reach"]:
        why.append("the rules let nothing reach the cloud, harmless fields included")
    if whole and "sensitive_may_reach" in rules and "cloud" not in rules["sensitive_may_reach"]:
        why.append("sends the whole input, sensitive fields included, to the cloud")
    sp = taskcard.get("splittable") or {}
    if sp.get("answer") == "no" and not (whole or opt["split"] in ("all_local", "rules")):
        why.append(f"the task card says the task cannot be split: {sp.get('reason') or 'no reason given'}")
    off = rules.get("offline") or {}
    if off.get("answer_when_offline") and (off.get("share") or 0) > 0:
        if opt["kind"] == "split" and opt["cloud"]:
            why.append("no answer offline")
        elif opt["kind"] == "local_first" and opt["stages"] == ["rules"]:
            why.append("no answer offline for items the rules cannot decide")
    return why


def device_check(opt: dict, rules: dict, profile) -> tuple:
    """(reasons this option is ruled out on the device class, memory verdict or None)."""
    why = []
    blocked = (profile or {}).get("blocked_splits") or {}
    for name in dict.fromkeys([opt["split"]] + opt["stages"] + ([opt["then"]] if opt["then"] else [])):
        if name in blocked:
            why.append(blocked[name])
    lim = rules.get("local_device") or {}
    if not opt["local_model"]:
        return why, None
    states = []
    for key, limkey, text in (("download_mb", "max_download_mb", "the local model is a {} MB download, limit {} MB"),
                              ("memory_mb", "max_memory_mb", "the local model needs {} MB of memory, limit {} MB")):
        limit = lim.get(limkey)
        if limit is None:
            continue
        have = (profile or {}).get(key)
        if have is None:
            states.append("unknown")
        elif have > limit:
            why.append(text.format(have, limit))
        else:
            states.append("fits")
    return why, ("unknown" if "unknown" in states else "fits" if states else None)


def device_classes(rules: dict, profiles: list) -> list:
    """[(class, profile or None)]: the classes in local_device.classes, else every profile."""
    by = {p.get("class"): p for p in profiles}
    names = list((rules.get("local_device") or {}).get("classes") or by)
    return [(c, by.get(c)) for c in names] or [(None, None)]


# ---------------------------------------------------------------- halves

def group_of(unit: tuple, cases: dict) -> str:
    """A case's group (family of near-copies), else its case id, so variants stay together."""
    return str(cases.get(unit, {}).get("group") or unit[0])


def halves(units: list, cases: dict, seed: int) -> tuple:
    """Tuning half A and report half B. Within each class, whole groups go to one side: largest
    group first, each to the half with fewer cases of that class; ties broken by the seed."""
    groups = {}
    for u in sorted(units):
        groups.setdefault(group_of(u, cases), []).append(u)
    strata = {}
    for g, us in sorted(groups.items()):
        strata.setdefault(str(cases.get(us[0], {}).get("class")), []).append(g)
    rng, a = random.Random(seed), set()
    for s in sorted(strata):
        gs = sorted(strata[s])
        rng.shuffle(gs)
        gs.sort(key=lambda g: -len(groups[g]))           # stable: equal sizes keep the seeded order
        size = [0, 0]
        for g in gs:
            side = 0 if size[0] < size[1] else 1 if size[0] > size[1] else rng.randrange(2)
            size[side] += len(groups[g])
            if side == 0:
                a.add(g)
    return (sorted(u for g in a for u in groups[g]),
            sorted(u for g, us in groups.items() if g not in a for u in us))


# ---------------------------------------------------------------- per-case outcomes

def outcome(line: dict) -> dict:
    """What one results line says about one case, in the numbers suggest needs."""
    ok = line.get("status", "ok") == "ok"
    q, lk = line.get("quality") or {}, line.get("leak") or {}
    tok, cost = line.get("tokens") or {}, line.get("cost") or {}
    sent = (line.get("cloud_messages") or 0) > 0
    eur = None if cost.get("cloud_eur") is None else cost["cloud_eur"] + (cost.get("local_eur") or 0)
    tin, tout = tok.get("local_in", 0), tok.get("local_out", 0)
    secs, secs_local = line.get("seconds"), line.get("seconds_local")
    if not sent:
        cloud_s = 0.0
    elif secs is not None and secs_local is not None:
        cloud_s = max(0.0, secs - secs_local)
    elif secs is not None and not line.get("standin") and tin == 0 and tout == 0:
        cloud_s = secs                       # known to do no local work: the whole time is the cloud's
    else:
        cloud_s = None                       # a stand-in's time cannot be split without seconds_local
    return {"score": (q.get("score") or 0.0) if ok else 0.0, "passed": bool(q.get("passed")) and ok,
            "conf": q.get("confidence") if ok else None,
            "direct": ((lk.get("direct") or {}).get("found") or 0) > 0,
            "any": (lk.get("found_exact") or 0) + (lk.get("found_near") or 0) > 0, "sent": sent, "eur": eur,
            "local_in": tin, "local_out": tout, "cloud_s": cloud_s}


def add(a, b):
    return None if a is None or b is None else a + b


def compose(opt: dict, data: dict, unit: tuple, threshold: float, offline: float):
    """[(weight, outcome)] for one case, or None when a needed line is missing.

    local_first: the stages run in order; the first one sure enough (confidence at least its
    threshold) decides; otherwise the `then` split's result stands, and the stages' local work
    is added. Offline items (share `offline`) run the same stages; when none is sure enough, the
    last stage decides whatever it says."""
    if opt["kind"] == "split":
        line = data[opt["split"]].get(unit)
        return None if line is None else [(1.0, outcome(line))]
    lines = [data[s].get(unit) for s in opt["stages"]] + [data[opt["then"]].get(unit)]
    if any(x is None for x in lines):
        return None
    outs = [outcome(x) for x in lines]
    thr = {"rules": RULES_THRESHOLD, "all_local": threshold}

    def local(o, ran, by):
        return dict(o, sent=False, direct=False, any=False, cloud_s=0.0, decided_by=by,
                    eur=sum_field(ran, "eur"), local_in=sum_field(ran, "local_in"),
                    local_out=sum_field(ran, "local_out"))
    def first_sure():
        for i, (stage, o) in enumerate(zip(opt["stages"], outs)):
            if o["conf"] is not None and o["conf"] >= thr[stage]:
                return local(o, outs[:i + 1], stage)
        return None
    online = first_sure()
    if online is None:
        up = outs[-1]
        online = dict(up, decided_by="then", eur=sum_field(outs, "eur"),
                      local_in=sum_field(outs, "local_in"), local_out=sum_field(outs, "local_out"))
    if offline <= 0:
        return [(1.0, online)]
    stages = outs[:-1]
    off = first_sure() or local(stages[-1], stages, "offline")
    return [(1.0 - offline, online), (offline, dict(off, decided_by="offline"))]


def sum_field(outs: list, key: str):
    total = 0.0
    for o in outs:
        total = add(total, o[key])
    return total


def outcomes(opt, data, units, threshold, offline) -> dict:
    out = {}
    for u in units:
        c = compose(opt, data, u, threshold, offline)
        if c is not None:
            out[u] = c
    return out


# ---------------------------------------------------------------- measuring

def matches(case: dict, among) -> bool:
    return all(case.get(k) == v for k, v in (among or {}).items())


def measure(req: dict, outs: dict, cases: dict, alpha: float, no_cloud: bool = False) -> dict:
    """Value, one-sided bound, verdict and n_needed of one requirement on the given cases.
    no_cloud: the option never calls the cloud, so its exposure is zero by design, not by measurement."""
    units = [u for u in sorted(outs) if matches(cases.get(u, {}), req["among"])]
    n = len(units)
    kind = "mean" if req["metric"] == "mean_score" else "rate"
    side, limit = req["side"], req["limit"]
    if no_cloud and req["metric"] in EXPOSURE_METRICS:
        return {"n": n, "value": 0.0, "bound": None, "verdict": "met", "by_design": True,
                "note": "sends nothing to the cloud by design"}
    if n == 0:
        return {"n": 0, "value": None, "bound": None, "verdict": "not_shown", "note": "no cases to measure on"}
    vals = {u: sum(w * VALUE[req["metric"]](o) for w, o in outs[u]) for u in units}
    mean = sum(vals.values()) / n
    clusters = {}
    for u in units:
        c = clusters.setdefault(group_of(u, cases), [0.0, 0])
        c[0] += vals[u]
        c[1] += 1
    var = sum((v - mean) ** 2 for v in vals.values()) / n       # from the values: fractional when offline is blended
    n_eff = effective_n(clusters, var)
    low, high = bound_pair(kind, mean, n_eff, alpha)
    out = {"n": n, "n_effective": n_eff, "value": round(mean, 4), "k": round(mean * n, 3)}
    if side == "max" and limit <= 0:                       # nothing may be found
        if mean > 1e-12:
            out.update(bound=round(high, 4), verdict="fails")
        else:
            out.update(bound=round(high, 4), verdict="likely",
                       note=f"none found in {n}; the rate is below {pct(high)} at the stated confidence")
        return out
    perfect = bound_pair(kind, 1.0 if side == "min" else 0.0, n_eff, alpha)
    out["perfect_clears"] = bool(perfect[0] >= limit if side == "min" else perfect[1] <= limit)
    out["perfect_cases_needed"] = n_needed(kind, side, limit, mean, alpha, n / n_eff)["perfect"]
    if side == "min":
        bound = low
        verdict = ("fails" if high < limit else "met" if low >= limit else "not_shown" if perfect[0] < limit
                   else "likely" if mean >= limit else "unclear")
    else:
        bound = high
        verdict = ("fails" if low > limit else "met" if high <= limit else "not_shown" if perfect[1] > limit
                   else "likely" if mean <= limit else "unclear")
    out.update(bound=round(bound, 4), verdict=verdict,
               value_clears=bool(mean >= limit if side == "min" else mean <= limit))
    if verdict in ("not_shown", "likely", "unclear"):
        out["n_needed"] = n_needed(kind, side, limit, mean, alpha, n / n_eff)
    return out


def clears(req: dict, m: dict, use_bound: bool) -> bool:
    """Does the measured value (or its bound) clear the limit? A zero limit clears on the value
    only (nothing found), as `likely`: its bound clears only by design, as in the verdicts."""
    if m["value"] is None:
        return False
    if req["side"] == "max" and req["limit"] <= 0:
        return m["verdict"] == "met" if use_bound else m["value"] <= 1e-12
    x = m["bound"] if use_bound else m["value"]
    return x >= req["limit"] if req["side"] == "min" else x <= req["limit"]


def mix_mean(vals: dict, cases: dict, share) -> float | None:
    """Mean over cases, re-weighted to a class mix {class: share}. Classes not named share the rest
    in proportion to their cases. None when a named class has no cases."""
    if not vals:
        return None
    if not share:
        return sum(vals.values()) / len(vals)
    by = {}
    for u, v in vals.items():
        by.setdefault(cases.get(u, {}).get("class"), []).append(v)
    if any(c not in by for c, s in share.items() if s > 0):
        return None
    rest = [c for c in by if c not in share]
    rest_n = sum(len(by[c]) for c in rest)
    left = max(0.0, 1.0 - sum(share.values()))
    w = {c: s for c, s in share.items() if c in by}
    w.update({c: left * len(by[c]) / rest_n for c in rest})
    total = sum(w.values())
    return None if total <= 0 else sum(w[c] * sum(by[c]) / len(by[c]) for c in w) / total


def unit_values(outs: dict, key: str) -> dict:
    """{unit: weighted value of one outcome field}, None for a unit when the field is unknown."""
    out = {}
    for u, pairs in outs.items():
        total = 0.0
        for w, o in pairs:
            total = None if total is None or o[key] is None else total + w * float(o[key])
        out[u] = total
    return out


def money_and_shares(outs: dict, cases: dict, rules: dict) -> dict:
    """Share of cases sent to the cloud and cost per case: on the real-use mix when given, and at
    both ends of its range. Cost is a list-price estimate: within_est or over_est, never met."""
    vol = rules.get("volume") or {}
    has_class = any(cases.get(u, {}).get("class") is not None for u in outs)
    share = vol.get("class_share") if has_class else None
    sent = unit_values(outs, "sent")
    eur = unit_values(outs, "eur")
    eur_known = None not in eur.values()
    limit = rules.get("max_eur_per_case")
    if limit is None and rules.get("max_eur_per_1000") is not None:
        limit = rules["max_eur_per_1000"] / 1000

    def at(mix):
        e = mix_mean(eur, cases, mix) if eur_known else None
        return {"cases_sent": round4(mix_mean(sent, cases, mix)), "eur_per_case": round6(e),
                "verdict": None if limit is None else "unknown" if e is None else
                ("within_est" if e <= limit else "over_est")}
    out = at(share)
    out["mix"] = "real-use mix" if share else "case mix"
    month = vol.get("cases_per_month")
    out["eur_per_1000"] = None if out["eur_per_case"] is None else round(out["eur_per_case"] * 1000, 4)
    out["eur_per_month"] = (None if out["eur_per_case"] is None or not month
                            else round(out["eur_per_case"] * month, 2))
    out["at_range"] = []
    if share is not None:
        for cls, ends in sorted((vol.get("class_share_range") or {}).items()):
            for end in ends:
                out["at_range"].append(dict(at(dict(share, **{cls: end})), **{"class": cls, "share": end}))
    out["limit_eur_per_case"] = limit
    return out


def round4(x):
    return None if x is None else round(x, 4)


def round6(x):
    return None if x is None else round(x, 6)


# ---------------------------------------------------------------- time estimates

def local_seconds(profile, tin, tout):
    """Local time of one case from a device profile: load (if known) + prefill + decode."""
    if profile is None or tin is None or tout is None:
        return None
    pre, dec = profile.get("prefill_tok_per_s"), profile.get("decode_tok_per_s")
    if not pre or not dec:
        return None
    if tin + tout == 0:
        return 0.0
    return (profile.get("load_s") or 0.0) + tin / pre + tout / dec


def v_est(slow: float, fast: float, cap: float) -> str:
    """An estimate fits only when its slow end fits. It is never `met`."""
    return "fits_est" if slow <= cap else "does_not_fit_est" if fast > cap else "unclear_est"


def time_estimates(opt: dict, outs: dict, profile, rules: dict) -> dict:
    """95th-percentile local time and end-to-end time per case, with the profile's band."""
    online = [pairs[0][1] for _, pairs in sorted(outs.items())]
    band = (profile or {}).get("band") or DEFAULT_BAND
    warm_only = profile is not None and profile.get("load_s") is None
    local, e2e = {}, {}
    loc = [local_seconds(profile, o["local_in"], o["local_out"]) for o in online]
    if not opt["local_model"]:
        local = {"verdict": None, "note": "no local model" + ("; rules take no time" if "rules" in
                                                                [opt["split"]] + opt["stages"] else "")}
        loc = [0.0] * len(online)
    elif profile is None:
        local = {"verdict": "not_shown_est", "note": "no device profile"}
    elif None in loc or not loc:
        local = {"verdict": "not_shown_est", "note": "token counts or device speeds missing"}
    else:
        p = p95(loc)
        local = {"p95_s": round(p, 1), "fast_s": round(p / band, 1), "slow_s": round(p * band, 1), "band": band}
        cap = rules.get("max_local_seconds_per_case")
        local["verdict"] = None if cap is None else v_est(p * band, p / band, cap)
        if local["verdict"] == "fits_est" and warm_only:
            local["verdict"] = "fits_warm_est"
    cloud = [o["cloud_s"] for o in online]
    cap = rules.get("max_seconds_per_case")
    if not online:
        e2e = {"verdict": None, "note": "no cases"}
    elif None in cloud:
        e2e = {"verdict": "not_shown_est" if cap is not None else None,
               "note": "the cloud part of the time is not known: stand-in time without seconds_local"}
    elif None in loc:
        e2e = {"verdict": "not_shown_est" if cap is not None else None, "note": local.get("note")}
    else:
        p = p95([a + b for a, b in zip(loc, cloud)])
        fast = p95([a / band + b / CLOUD_BAND for a, b in zip(loc, cloud)])
        slow = p95([a * band + b * CLOUD_BAND for a, b in zip(loc, cloud)])
        e2e = {"p95_s": round(p, 1), "fast_s": round(fast, 1), "slow_s": round(slow, 1)}
        e2e["verdict"] = None if cap is None else v_est(slow, fast, cap)
        if e2e["verdict"] == "fits_est" and warm_only and opt["local_model"]:
            e2e["verdict"] = "fits_warm_est"
    return {"local": local, "end_to_end": e2e}


# ---------------------------------------------------------------- tuning

def threshold_grid(opt: dict, data: dict, units: list) -> list:
    """Distinct all_local confidences on the tuning half, plus 0 (always decide) and NEVER."""
    confs = sorted({round(float(c), 6) for u in units
                    for c in [((data["all_local"].get(u) or {}).get("quality") or {}).get("confidence")]
                    if c is not None})
    if len(confs) > GRID_MAX - 2:
        confs = sorted({confs[round(i * (len(confs) - 1) / (GRID_MAX - 3))] for i in range(GRID_MAX - 2)})
    return sorted({0.0, *confs, NEVER})


def tune(opt: dict, data: dict, units_a: list, reqs: list, cases: dict, alpha: float, rules: dict, offline: float):
    """The cheapest threshold on half A whose every measured requirement clears with its bound;
    failing that, on the measured value; failing that, fewest misses, then best mean score."""
    best = None
    for t in threshold_grid(opt, data, units_a):
        outs = outcomes(opt, data, units_a, t, offline)
        ms = [measure(r, outs, cases, alpha, not opt["cloud"]) for r in reqs]
        money = money_and_shares(outs, cases, rules)
        cost = money["eur_per_case"] if money["eur_per_case"] is not None else math.inf
        sent = money["cases_sent"] if money["cases_sent"] is not None else math.inf
        score = sum(w * o["score"] for p in outs.values() for w, o in p) / max(1, len(outs))
        if all(clears(r, m, True) for r, m in zip(reqs, ms)):
            key, how = (0, cost, sent), "every bound clears on half A"
        elif all(clears(r, m, False) for r, m in zip(reqs, ms)):
            key, how = (1, cost, sent), "every measured value clears on half A, not every bound"
        else:
            missed = sum(not clears(r, m, False) for r, m in zip(reqs, ms))
            key, how = (2, missed, -score), "no threshold clears every requirement on half A"
        if best is None or key < best[0]:
            best = (key, t, how, {r["id"]: m.get("value") for r, m in zip(reqs, ms)}, len(outs))
    return {"threshold": best[1], "how": best[2], "values_on_a": best[3], "n_a": best[4]}


# ---------------------------------------------------------------- the whole step

def evaluate(inp: dict, alpha: float, seed: int) -> dict:
    tc, data, cases = inp["taskcard"], inp["data"], inp["cases"]
    rules = tc.get("rules") or {}
    reqs, req_notes = requirements(rules, data, cases)
    opts, missing, unchecked = build_menu(data)
    classes = device_classes(rules, inp["profiles"])
    offline = float((rules.get("offline") or {}).get("share") or 0.0)
    units = sorted({u for lines in data.values() for u in lines})
    half_a, half_b = halves(units, cases, seed)

    for o in opts:
        o["ruled_out"], o["memory"] = {}, {}
        common = common_reasons(o, tc)
        for cls, prof in classes:
            why, mem = device_check(o, rules, prof)
            o["ruled_out"][str(cls)] = common + why
            o["memory"][str(cls)] = mem
        o["ruled_out_everywhere"] = all(o["ruled_out"].values())
    alive = [o for o in opts if not o["ruled_out_everywhere"]]
    alpha_each = alpha / max(1, len(alive) * len(reqs))

    for o in opts:
        if o["knob"]:
            o["tuning"] = tune(o, data, half_a, reqs, cases, alpha_each, rules, offline)
            o["reported_on"], report = "half B", half_b
            threshold = o["tuning"]["threshold"]
        else:
            o["reported_on"], report, threshold = "all cases", units, None
        outs = outcomes(o, data, report, threshold, offline if o["kind"] == "local_first" else 0.0)
        o["n"] = len(outs)
        o["offline_blended"] = o["kind"] == "local_first" and offline > 0
        o["measured"] = {r["id"]: measure(r, outs, cases, alpha_each, not o["cloud"]) for r in reqs}
        o["money"] = money_and_shares(outs, cases, rules)
        if o["kind"] == "local_first":
            o["decided_locally"] = round4(sum(p[0][1]["decided_by"] != "then" for p in outs.values())
                                          / max(1, len(outs)))
        o["time"] = {str(cls): time_estimates(o, outs, prof, rules) for cls, prof in classes}
        grade(o, classes)
    order = {o["id"]: i for i, o in enumerate(opts)}
    opts.sort(key=lambda o: (o["ruled_out_everywhere"], not o["meets_measured"], o["n_measured_fails"], o["n_fails"], o["open_points"],
                             o["money"]["eur_per_case"] if o["money"]["eur_per_case"] is not None else math.inf,
                             order[o["id"]]))
    for i, o in enumerate(opts, 1):
        o["rank"] = i
    winners = [o for o in opts if not o["ruled_out_everywhere"] and o["meets_measured"]]
    return {"reqs": reqs, "req_notes": req_notes, "options": opts, "missing": missing, "unchecked": unchecked,
            "classes": classes, "offline": offline, "half_a": half_a, "half_b": half_b, "units": units,
            "alpha_each": alpha_each, "alive": len(alive), "winners": winners[:3]}


def grade(o: dict, classes: list) -> None:
    """Fails and open points per device class; the option keeps its best usable class."""
    measured = [m["verdict"] for m in o["measured"].values()]
    o["meets_measured"] = bool(measured) and all(v == "met" for v in measured)
    o["n_measured_fails"] = sum(v == "fails" for v in measured)
    o["per_class"] = {}
    for cls, _ in classes:
        k = str(cls)
        t = o["time"][k]
        words = measured + [o["money"]["verdict"], t["local"].get("verdict"), t["end_to_end"].get("verdict"),
                            o["memory"][k]]
        words = [w for w in words if w]
        o["per_class"][k] = {"n_fails": sum(w in BAD for w in words),
                             "open_points": sum(w not in GOOD and w not in BAD for w in words)}
    usable = [o["per_class"][str(c)] for c, _ in classes if not o["ruled_out"][str(c)]]
    o["n_fails"] = min((x["n_fails"] for x in usable), default=99)
    o["open_points"] = min((x["open_points"] for x in usable), default=99)


# ---------------------------------------------------------------- the sheet

def pct(x, d=1) -> str:
    return "n/a" if x is None else f"{100 * x:.{d}f}%"


def num(x, d=3) -> str:
    return "n/a" if x is None else f"{x:.{d}f}"


def cls_name(cls, classes=None) -> str:
    return "any device" if cls in (None, "None") else str(cls)


def req_text(r: dict) -> str:
    among = "".join(f" among {k} = {v}" for k, v in (r["among"] or {}).items())
    sign = "at least" if r["side"] == "min" else "at most"
    if r["side"] == "max" and r["limit"] <= 0:
        return f"{r['name']}: {r['metric']}{among} none"
    limit = f"{r['limit']:.3f}" if r["metric"] == "mean_score" else pct(r["limit"])
    return f"{r['name']}: {r['metric']}{among} {sign} {limit}"


def word(m: dict) -> str:
    """The verdict in words; `not shown` also says when the measured value misses the limit."""
    return WORDS[m["verdict"]] + (", value misses" if m["verdict"] == "not_shown"
                                  and m.get("value_clears") is False else "")


def cell(r: dict, m: dict) -> str:
    if m.get("by_design"):
        return "0 (sends nothing to the cloud by design) met"
    if m["value"] is None:
        return WORDS[m["verdict"]]
    if r["metric"] == "mean_score":
        v, b = num(m["value"]), num(m["bound"])
    else:
        v, b = pct(m["value"]), pct(m["bound"])
    side = "at least" if r["side"] == "min" else "at most"
    return f"{v} ({side} {b}) {word(m)}"


def time_cell(t: dict) -> str:
    if t.get("p95_s") is None:
        return (WORDS[t["verdict"]] + ": " if t.get("verdict") else "") + (t.get("note") or "n/a")
    text = f"{t['p95_s']:g} s ({t['fast_s']:g} to {t['slow_s']:g})" if t["fast_s"] != t["slow_s"] \
        else f"{t['p95_s']:g} s"
    return text + (f" {WORDS[t['verdict']]}" if t.get("verdict") else "")


def result_cell(o: dict, classes: list) -> str:
    if o["ruled_out_everywhere"]:
        return "ruled out: " + "; ".join(dict.fromkeys(w for ws in o["ruled_out"].values() for w in ws))
    parts = []
    if o["meets_measured"]:
        parts.append("meets every measured requirement")
    for cls, _ in classes:
        k = str(cls)
        if o["ruled_out"][k]:
            parts.append(f"ruled out on {cls_name(cls, classes)}: " + "; ".join(o["ruled_out"][k]))
    parts.append(f"fails: {o['n_fails']}, open points: {o['open_points']}")
    return "; ".join(parts)


def open_points(o: dict, reqs: list, classes: list) -> list:
    """Plain lines: every verdict that is not good, per requirement and device class."""
    out = []
    for r in reqs:
        m = o["measured"][r["id"]]
        if m["verdict"] != "met":
            out.append(f"{r['name']}: {WORDS[m['verdict']]}")
    if o["money"]["verdict"] and o["money"]["verdict"] != "within_est":
        out.append(f"cost: {WORDS[o['money']['verdict']]}")
    for cls, _ in classes:
        k = str(cls)
        if o["ruled_out"][k]:
            continue
        for what, t in (("local time", o["time"][k]["local"]), ("end-to-end time", o["time"][k]["end_to_end"])):
            if t.get("verdict") and t["verdict"] not in GOOD:
                out.append(f"{what} on {cls_name(cls, classes)}: {WORDS[t['verdict']]}")
        if o["memory"][k] == "unknown":
            out.append(f"memory on {cls_name(cls, classes)}: unknown")
    return out


def settle_text(o: dict, reqs: list) -> str:
    """What would settle an option's measured requirements: the cases needed."""
    parts = []
    for r in reqs:
        m = o["measured"][r["id"]]
        nn = m.get("n_needed")
        if m["verdict"] == "met":
            continue
        if nn:
            bit = f"{r['name']}: {WORDS[m['verdict']]} on {m['n']} cases"
            if m.get("value_clears") is False:
                bit += ", and the measured value misses the limit"
            if nn.get("perfect") and m["verdict"] == "not_shown":
                bit += f"; a perfect value would need {nn['perfect']} cases"
            if nn.get("measured") and not (m["verdict"] == "not_shown" and nn["measured"] == nn.get("perfect")):
                bit += f"; the measured value would need about {nn['measured']} if it held"
            parts.append(bit)
        elif m.get("note"):
            parts.append(f"{r['name']}: {WORDS[m['verdict']]}, {m['note']}")
        else:
            parts.append(f"{r['name']}: {WORDS[m['verdict']]}")
    return "; ".join(parts) or "every measured requirement is met"


def headline(ev: dict) -> list:
    if not ev["reqs"]:
        return ["**No measured requirements to check. No suggestion.**"]
    if ev["winners"]:
        names = ", ".join(o["label"] for o in ev["winners"])
        return [f"**Suggested for these requirements: {names}, with open points (estimates).**"]
    out = ["**No option meets every measured requirement. No suggestion.**", ""]
    close = [o for o in ev["options"] if not o["ruled_out_everywhere"]][:3]
    if close:
        out.append("Closest options, and what would settle them:")
        out.append("")
        out += [f"- {o['label']}: {settle_text(o, ev['reqs'])}." for o in close]
    return out


def confidence_lines(ev: dict, data: dict) -> list:
    """Does the local model's stated confidence separate its right answers from its wrong ones?
    Shown on half A, where thresholds are chosen. A gate can only help when it does."""
    lines = data.get("all_local") or {}
    if not any(o["knob"] for o in ev["options"]):
        return []
    right, wrong = [], []
    for u in ev["half_a"]:
        line = lines.get(u)
        conf = ((line or {}).get("quality") or {}).get("confidence")
        if conf is None:
            continue
        (right if (line.get("quality") or {}).get("passed") else wrong).append(conf)
    if not right or not wrong:
        return []
    mean = lambda xs: sum(xs) / len(xs)
    return [f"- Confidence of all_local on half A: right answers {mean(right):.2f} on average ({len(right)}), "
            f"wrong answers {mean(wrong):.2f} ({len(wrong)}). A threshold can only send the wrong ones up "
            "when they carry lower confidence than the right ones."]


def markdown(inp: dict, ev: dict, alpha: float, seed: int) -> str:
    tc = inp["taskcard"]
    rules = tc.get("rules") or {}
    reqs, classes, opts = ev["reqs"], ev["classes"], ev["options"]
    run_id = inp["results"][0].get("run_id", "run")
    L = [f"# Suggestion sheet: {run_id}", "",
         f"Task `{tc.get('task_id', 'unknown')}` ({tc.get('partner', 'unknown')}). Results contract "
         f"{', '.join(inp['contracts'])}; task card {inp['taskcard_path']}. Home file: it names case ids.", ""]
    L += headline(ev)
    knobbed = [o for o in opts if o["knob"]]
    L += ["", "## How this was worked out", "",
          f"- Cases: {len(ev['units'])}. " + (
              f"Options with a threshold are tuned on half A ({len(ev['half_a'])} cases) and reported on half B "
              f"({len(ev['half_b'])} cases); the others are reported on all cases. Halves by class, whole groups "
              f"on one side, seed {seed}." if knobbed else
              "No option has a threshold to tune, so every option is reported on all cases."),
          f"- Error budget: {pct(alpha, 0)} one-sided, shared over {ev['alive']} options not ruled out x "
          f"{len(reqs)} measured requirements: {pct(ev['alpha_each'], 2)} each (Bonferroni).",
          "- Bounds: shares use the exact one-sided Clopper-Pearson bound; the mean score uses Hoeffding's bound, "
          "which holds for any scores between 0 and 1 and is wide. With groups of near-copies the bound uses an "
          "effective number of cases.",
          "- Verdicts: met (bound clears), likely (value clears, bound does not), unclear (value misses, bound does "
          "not rule it out), fails (bound on the wrong side), not shown (even a perfect value could not clear on "
          "this many cases).",
          "- Estimated, never met: cost (list prices of the run), local time (device profile and token counts), "
          "end-to-end time (local estimate plus the measured cloud part). Stand-in seconds are never used as "
          f"local time. The measured cloud part gets an error band of {CLOUD_BAND:g} (our judgement): it may be "
          f"that many times faster or slower on another day or network.",
          "- Shares sent and cost are on the " + ("real-use class mix of rules.volume." if any(
              o["money"]["mix"] == "real-use mix" for o in opts) else "case mix (no real-use class mix given)."),
          ]
    if ev["offline"]:
        L.append(f"- Offline share {pct(ev['offline'], 0)}: blended into every local_first rate (offline items "
                 "run the same local stages; when none is sure enough, the last one decides).")
    if inp["repeats"]:
        L.append("- Repeats beyond the first are not used.")
    L += confidence_lines(ev, inp["data"])
    L += ["", "## Requirements", "", "| Requirement | Kind | Why |", "|---|---|---|"]
    why = rules.get("why") or {}
    for r in reqs:
        key = r["id"].split("[")[0]
        kind = "measured"
        if r["side"] == "max" and r["limit"] <= 0:
            kind = ("measured; a zero limit is met only by splits that send nothing by design, "
                    "a measured split reaches likely at best")
        L.append(f"| {req_text(r)} | {kind} | {why.get(r['name']) or why.get(key) or r.get('derived') or ''} |")
    for key, label in (("max_eur_per_case", "cost at most {} EUR per case"),
                       ("max_eur_per_1000", "cost at most {} EUR per 1000 cases"),
                       ("max_seconds_per_case", "end-to-end time, 95th percentile, at most {} s"),
                       ("max_local_seconds_per_case", "local time, 95th percentile, at most {} s")):
        if rules.get(key) is not None:
            L.append(f"| {label.format(rules[key])} | estimate | {why.get(key, '')} |")
    lim = rules.get("local_device") or {}
    if lim:
        bits = [f"{k.replace('max_', '').replace('_mb', '')} at most {v} MB" for k, v in lim.items()
                if k.startswith("max_") and v is not None]
        L.append(f"| local device: {', '.join(bits) or 'no limits'}; classes "
                 f"{', '.join(str(c) for c, _ in classes)} | rules out | {why.get('local_device', '')} |")
    for k, text in (("sensitive_may_reach", "sensitive fields may reach"), ("harmless_may_reach",
                                                                             "harmless fields may reach")):
        if k in rules:
            L.append(f"| {text}: {', '.join(rules[k]) or 'nothing'} | rules out | {why.get(k, '')} |")
    L += [f"- {n}" for n in ev["req_notes"]]

    L += ["", "## Options, ranked", ""]
    head = ["#", "Option", "n"] + [r["name"] for r in reqs] + ["Cases sent", "Cost EUR per case / 1000 / month",
                                                              "Local time p95 (est.)", "End-to-end p95 (est.)",
                                                              "Result"]
    L += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    multi = len(classes) > 1
    for o in opts:
        m = o["money"]
        cost = (f"{num(m['eur_per_case'], 4)} / {num(m['eur_per_1000'], 2)} / "
                f"{num(m['eur_per_month'], 0) if m['eur_per_month'] is not None else 'n/a'}"
                + (f" {WORDS[m['verdict']]}" if m["verdict"] else ""))
        loc = "<br>".join((f"{cls_name(c, classes)}: " if multi else "") + time_cell(o["time"][str(c)]["local"])
                          for c, _ in classes)
        e2e = "<br>".join((f"{cls_name(c, classes)}: " if multi else "") +
                          time_cell(o["time"][str(c)]["end_to_end"]) for c, _ in classes)
        n = f"{o['n']} ({o['reported_on']})"
        if o["knob"]:
            n += f", threshold {o['tuning']['threshold']:g} from half A"
            if o["tuning"]["threshold"] <= 0:
                n += " (the local stages decide every item: nothing goes up)"
        L.append(f"| {o['rank']} | {o['label']} | {n} | " + " | ".join(cell(r, o["measured"][r["id"]]) for r in reqs)
                 + (" | " if reqs else "") + f"{pct(m['cases_sent'])} | {cost} | {loc} | {e2e} | "
                 + f"{result_cell(o, classes)} |")
    L.append("")
    L.append("Value (bound) verdict. Time: 95th percentile, then fast and slow ends of the device profile's band.")
    ranged = [o for o in opts if o["money"]["at_range"]]
    if ranged:
        L += ["", "Cost and cases sent at the ends of the class-share range:", ""]
        for o in ranged:
            L.append(f"- {o['label']}: " + "; ".join(
                f"{a['class']} {pct(a['share'], 0)}: {pct(a['cases_sent'])} sent, {num(a['eur_per_case'], 4)} EUR "
                f"per case{' ' + WORDS[a['verdict']] if a['verdict'] else ''}" for a in o["money"]["at_range"]))
    tuned = [o for o in opts if o["knob"]]
    if tuned:
        L += ["", "Thresholds chosen on half A:", ""]
        for o in tuned:
            t = o["tuning"]
            L.append(f"- {o['label']}: all_local decides when its confidence is at least {t['threshold']:g} "
                     f"({t['how']}; {t['n_a']} cases). Decided locally on half B: {pct(o['decided_locally'])}.")

    L += ["", "## Ruled out", ""]
    out = [o for o in opts if any(o["ruled_out"].values())]
    for o in out:
        per = {}
        for c, _ in classes:
            for w in o["ruled_out"][str(c)]:
                per.setdefault(w, []).append(cls_name(c, classes))
        L.append(f"- {o['label']}: " + "; ".join(w + (f" (on {', '.join(cs)})" if multi and len(cs) < len(classes)
                                                       else "") for w, cs in per.items()) + ".")
    if not out:
        L.append("- Nothing.")
    L += ["", "## Not available", ""]
    L += [f"- {x['option']}: {x['reason']}." for x in ev["missing"]] or ["- Nothing."]
    L += [f"- {name}: not checked (menu cap {MENU_CAP})." for name in ev["unchecked"]]

    L += ["", "## Device classes", ""]
    if not inp["profiles"]:
        L.append("- No device profile: local time is not shown.")
    for c, p in classes:
        if c is None:
            continue
        if p is None:
            L.append(f"- {c}: no device profile for this class.")
            continue
        L.append(f"- {c}: {p.get('label', '')}. Download {_mb(p.get('download_mb'))}, memory "
                 f"{_mb(p.get('memory_mb'))}, prefill {p.get('prefill_tok_per_s', 'unknown')} and decode "
                 f"{p.get('decode_tok_per_s', 'unknown')} tokens per second, load "
                 f"{'not known' if p.get('load_s') is None else str(p['load_s']) + ' s'}, band "
                 f"{p.get('band') or str(DEFAULT_BAND) + ' (assumed)'}. Basis: {p.get('basis', 'not stated')}."
                 + (f" Source: {p['source']}." if p.get("source") else "") + f" From the {inp['device_source']}.")
        for note in p.get("not_modelled") or []:
            L.append(f"  - Not modelled: {note}")

    L += ["", "## What the cases can and cannot show", ""]
    for r in reqs:
        shown = [o for o in opts if not o["ruled_out_everywhere"]]
        ms = [(o, o["measured"][r["id"]]) for o in shown]
        measured = [(o, m) for o, m in ms if not m.get("by_design") and m["value"] is not None]
        # independent of the verdict: could even a perfect value clear the limit on this option's cases?
        never = [(o, m) for o, m in measured if m.get("perfect_clears") is False]
        line = f"- {r['name']}: "
        if r["side"] == "max" and r["limit"] <= 0:
            line += ("no number of cases can show a rate of exactly zero; with none found the sheet gives the "
                     "upper bound instead. Only a split that sends nothing meets it, by design.")
        elif not measured:
            line += "nothing to measure on these cases."
        elif never:
            need = sorted(m["perfect_cases_needed"] for _, m in never if m.get("perfect_cases_needed"))
            if len(never) < len(measured):
                who = ", ".join(o["label"] for o, _ in never)
            elif len(measured) == len(ms):
                who = "any option not ruled out"
            else:
                who = "any measured option (the others meet it by design)"
            much = ("more than 1,000,000 cases" if not need else f"{need[0]} cases" if need[0] == need[-1]
                    else f"{need[0]} to {need[-1]} cases, depending on the option")
            line += f"cannot be shown for {who} on these cases, even with a perfect value. That would need {much}."
        else:
            line += "the cases are enough to show it, if the value is good enough."
        L.append(line)
    for o in [o for o in opts if not o["ruled_out_everywhere"]][:3]:
        L.append(f"- {o['label']}: {settle_text(o, reqs)}.")

    L += ["", "## Open points per option", ""]
    for o in opts:
        if o["ruled_out_everywhere"]:
            continue
        pts = open_points(o, reqs, classes)
        L.append(f"- {o['label']}: " + ("; ".join(pts) if pts else "none") + ".")

    L += ["", "## Caveats", "",
          "- Results that used a stand-in for the local model show quality and what reached the cloud. Their "
          "time says nothing about a real local machine.",
          "- Leak counts are a lower bound: string matching misses paraphrase, translation and secrets spread "
          "over several messages.",
          "- Bounds hold for cases like these only. They give no guarantee for new campaigns, document types, "
          "languages or model versions.",
          "- Cost is a list-price estimate; subscriptions have no per-call bill. Local running cost is not counted.",
          "- A threshold is never reported on the cases it was chosen on."]
    if inp.get("stack_note"):
        L += [f"- Note from run.json on how requests were sent: {inp['stack_note']}",
              "- Local time estimates use the run's token counts, so they include any text such a harness added "
              "to the prompts."]
    return "\n".join(L) + "\n"


def to_json(inp: dict, ev: dict, alpha: float, seed: int) -> dict:
    tc = inp["taskcard"]
    keep = ("id", "label", "kind", "split", "stages", "then", "rank", "n", "reported_on", "offline_blended",
            "ruled_out", "ruled_out_everywhere", "memory", "measured", "money", "time", "per_class",
            "meets_measured", "n_fails", "open_points", "tuning", "decided_locally")
    options = []
    for o in ev["options"]:
        x = {k: o[k] for k in keep if k in o}
        x["open_point_list"] = open_points(o, ev["reqs"], ev["classes"])
        options.append(x)
    head = headline(ev)
    return {"contract": CONTRACT, "kind": "suggest", "run_id": inp["results"][0].get("run_id"),
            "partner": tc.get("partner"), "task_id": tc.get("task_id"),
            "inputs": {"results_contracts": inp["contracts"], "taskcard": inp["taskcard_path"],
                       "cases": inp["cases_path"], "devices": inp["device_source"]},
            "alpha": alpha, "alpha_each": ev["alpha_each"], "options_not_ruled_out": ev["alive"], "seed": seed,
            "cases": {"n": len(ev["units"]), "half_a": [list(u) for u in ev["half_a"]],
                      "half_b": [list(u) for u in ev["half_b"]]},
            "requirements": ev["reqs"], "requirement_notes": ev["req_notes"],
            "estimates": {k: (tc.get("rules") or {}).get(k) for k in
                          ("max_eur_per_case", "max_eur_per_1000", "max_seconds_per_case",
                           "max_local_seconds_per_case", "local_device", "offline", "volume", "rank_by")},
            "device_classes": [{"class": c, "profile": p} for c, p in ev["classes"]],
            "headline": head[0].strip("*"), "suggested": [o["label"] for o in ev["winners"]],
            "options": options, "not_available": ev["missing"], "not_checked": ev["unchecked"]}


def suggest(run_dir: Path, taskcard=None, cases=None, facts=None, out=None, alpha: float = 0.05,
            seed: int = 7) -> int:
    run_dir = Path(run_dir)
    if not 0 < alpha < 1:
        raise ConfigError("--alpha must be between 0 and 1")
    inp = load_inputs(run_dir, taskcard, cases, facts)
    if (inp["taskcard"].get("rules") or {}).get("rank_by", "cost") != "cost":
        raise ConfigError("rules.rank_by: only `cost` is implemented")
    ev = evaluate(inp, alpha, seed)
    out = Path(out) if out else run_dir
    out.mkdir(parents=True, exist_ok=True)
    md = markdown(inp, ev, alpha, seed)
    write_text(out / "suggest.json", json_text(to_json(inp, ev, alpha, seed)))
    write_text(out / "suggest.md", md)
    print(md)
    return 0
