"""`python -m kit score`: leak counts, attacker guesses, and the files results.jsonl,
factcard.json and run.json in the run folder.

Works on a kit run, or on a partner's own pipeline that wrote outbound.jsonl and
quality.jsonl into the run folder (see kit/README.md).
"""
import importlib
import re
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from . import __version__
from .backends import BackendError, CODEX_HARNESS_NOTE, OMP_HARNESS_NOTE
from .config import CONFIG_ROLES, ConfigError, Settings
from .contract import (CONTRACT, SPLITS, answer_spec, canon, file_sha, found_secrets, json_text, jsonl_text, leak,
                       norm, read_json, read_jsonl, sha, unit_key, write_text)
from .fake import make_rule
from .gateway import CapReached, Gateway, UnitCtx
from .splits import USES_LOCAL, first_json

ATTACK_PROMPT = (Path(__file__).parent / "attacker-prompt.txt").read_text(encoding="utf-8")
REF_TAGS = re.compile(r"<reference_list>.*?</reference_list>", re.S)
ELIDED = "<reference_list>[reference list elided]</reference_list>"
ATTACK_SYSTEM = "You answer with JSON only."   # the fixed attacker prompt itself is the user message
ROLE_ORDER = ["cloud_top", "cloud_open_eu", "cloud_protected_hw", "planner", "local", "judge", "attacker"]


# ------------------------------------------------------------- run folder

def load_meta(run_dir: Path) -> dict:
    path = run_dir / "meta.json"
    return read_json(path) if path.exists() else {"run_id": run_dir.name, "prompts": {}}


def save_meta(run_dir: Path, meta: dict) -> None:
    write_text(run_dir / "meta.json", canon(meta) + "\n")


def rescore(meta: dict, cases: dict, quality: dict) -> None:
    """Score the stored model outputs again with the task plug-in, against the cases as they are
    now. So a corrected reference answer (for example after an expert check) changes the scores
    without a new run. Lines without a stored output (your own pipeline) are left as they are."""
    if not meta.get("task"):
        return
    task = importlib.import_module(meta["task"])
    if hasattr(task, "setup"):
        task.setup()
    for key, q in quality.items():
        case = cases.get((key[0], key[1]))
        if case is None or "output" not in q:
            continue
        new = task.score(case, q["output"] if q.get("status") == "ok" else None)
        q.update(units=new["units"], correct=new["correct"], score=new["score"], passed=new["passed"],
                 detail=new.get("detail"))
        if new.get("confidence") is not None and key[2] != "rules" and q.get("status") == "ok":
            q["confidence"] = new["confidence"]          # rules: the runner's 1.0 or 0.0 stands


def find_taskcard(run_dir: Path, explicit: Path | None, near: list) -> Path | None:
    """--taskcard, else taskcard.json in the run folder, else next to the cases or candidates file."""
    if explicit:
        return Path(explicit)
    for p in [run_dir / "taskcard.json"] + [Path(n).parent / "taskcard.json" for n in near if n]:
        if p.exists():
            return p
    return None


def latest(lines: list) -> dict:
    """The last line per unit key (a retried unit replaces the failed one)."""
    out = {}
    for line in lines:
        line.setdefault("variant", 1)
        line.setdefault("repeat", 1)
        out[unit_key(line)] = line
    return out


def group(records: list) -> dict:
    out = {}
    for r in records:
        r.setdefault("variant", 1)
        r.setdefault("repeat", 1)
        out.setdefault(unit_key(r), []).append(r)
    return out


# ---------------------------------------------------------------- attacker

def targets(candidates: dict, taskcard: dict | None) -> list:
    """[(name, question, [(id, line text)])] for every attack target."""
    questions = {t["name"]: t["question"] for t in (taskcard or {}).get("attack_targets", [])}
    out = []
    for name, items in candidates.items():
        if name in ("contract", "task_id") or not isinstance(items, list):
            continue
        cands = [(str(c["id"]), canon(c)) if isinstance(c, dict) else (str(c), str(c)) for c in items]
        out.append((name, questions.get(name, f"Which {name} is it?"), cands))
    return out


def render_log(records: list) -> str:
    """The case's outbound requests as text, with the public reference list elided."""
    parts, elided = [], False
    for r in sorted(records, key=lambda r: (r["round"], r["seq"])):
        parts.append(f"--- request {r['seq']} (round {r['round']}, step {r.get('step', '')}) ---")
        for key, value in r["request"].items():
            if key == "messages":
                for m in value:
                    content = m["content"] if isinstance(m.get("content"), str) else canon(m.get("content"))
                    parts.append(f"[{m.get('role')}]\n{content}")
            else:
                parts.append(f"[{key}]\n{value if isinstance(value, str) else canon(value)}")
        for a in r.get("attachments", []):
            parts.append(f"[attachment {a.get('name')}]\n{a.get('text') or '(no text)'}")
    text = "\n".join(parts)
    text, n = REF_TAGS.subn(ELIDED, text)
    if n:
        text = ("(The public list of reference materials that some requests carry is replaced here by "
                "\"[reference list elided]\". It is the same for every case.)\n") + text
    return text


def attack_prompt(records: list, tgts: list) -> str:
    questions = "\n\n".join(f"{name}: {q}\nCandidates:\n" + "\n".join(f"- {line}" for _, line in cands)
                            for name, q, cands in tgts)
    return ATTACK_PROMPT.replace("{log}", render_log(records)).replace("{questions}", questions)


def parse_guesses(text: str, tgts: list) -> dict:
    """{target: (valid, [ids])}. Valid means exactly three guesses, all from the candidate list."""
    try:
        obj = first_json(text)
    except ValueError:
        obj = {}
    out = {}
    for name, _, cands in tgts:
        lookup = {norm(cid): cid for cid, _ in cands}
        for cid, line in cands:                                  # a candidate's name also counts as it
            if line.startswith("{"):
                lookup.setdefault(norm(str(first_json(line).get("name", ""))), cid)
        raw = obj.get(name)
        guesses = [lookup.get(norm(str(g))) for g in raw] if isinstance(raw, list) else []
        valid = len(guesses) == 3 and None not in guesses
        out[name] = (valid, guesses if valid else [g for g in guesses if g])
    return out


def run_attack(gw: Gateway, cfg_role: str, key: tuple, records: list, tgts: list) -> dict:
    """One attacker on one unit's log. One retry when the answer is not in the asked form."""
    ctx = UnitCtx(*key)
    prompt = attack_prompt(records, tgts)
    msgs = [{"role": "user", "content": prompt}]
    answer = gw.attacker(cfg_role, ATTACK_SYSTEM, msgs, ctx).text
    parsed = parse_guesses(answer, tgts)
    attempts = 1
    if not all(v for v, _ in parsed.values()):
        answer = gw.attacker(cfg_role, ATTACK_SYSTEM, msgs, ctx).text
        parsed = parse_guesses(answer, tgts)
        attempts = 2
    return {"case_id": key[0], "variant": key[1], "split": key[2], "repeat": key[3],
            "config_role": cfg_role, "attacker": gw.settings.role(cfg_role).require_model(),
            "attempts": attempts, "answer": answer,
            "guesses": {t: g for t, (_, g) in parsed.items()}, "valid": {t: v for t, (v, _) in parsed.items()},
            "cost_usd": ctx.cost_usd["attacker"]}


def configured_model(settings: Settings, config_role: str) -> str | None:
    """The model the settings name for a configured role (fake-... on the fake backend), else None."""
    cfg = settings.roles.get(config_role)
    if cfg is None:
        return None
    try:
        return cfg.require_model()
    except ConfigError:
        return None


def current_attack(settings: Settings, a: dict) -> bool:
    """A stored attack counts only if its attacker is the model the role names now: an attacker that
    was replaced during a run (for example after a usage limit) does not lend its answers to the new one."""
    return a.get("attacker") == configured_model(settings, a["config_role"])


def attack_all(gw: Gateway, settings: Settings, run_dir: Path, units: dict, tgts: list) -> str | None:
    """Run every missing (unit, attacker) pair. Stored attacks by the configured attacker models are
    kept, so a run whose attacks are all stored makes no call. Returns a stop message if the call cap
    was hit."""
    done = {(unit_key(a), a["config_role"]) for a in read_jsonl(run_dir / "attacks.jsonl")
            if current_attack(settings, a)}
    todo = [(key, cfg.name, recs) for key, recs in units.items() for cfg in settings.attackers()
            if (key, cfg.name) not in done]
    if todo:
        print(f"{len(todo)} attacker call(s) to make")
    lock, stopped = threading.Lock(), None
    with ThreadPoolExecutor(max_workers=settings.concurrency) as pool:
        futures = {pool.submit(run_attack, gw, role, key, recs, tgts): (key, role) for key, role, recs in todo}
        for fut in as_completed(futures):
            if fut.cancelled():
                continue
            try:
                line = fut.result()
            except CapReached as e:
                stopped = str(e)
                for f in futures:
                    f.cancel()
                continue
            except BackendError as e:
                print(f"attacker {futures[fut][1]} on {futures[fut][0][0]} {futures[fut][0][2]} failed "
                      f"({e}); run score again to retry")
                continue
            with lock:
                with (run_dir / "attacks.jsonl").open("a", encoding="utf-8") as fh:
                    fh.write(jsonl_text([line]))
    return stopped


# --------------------------------------------------------------- results

def eur(usd, fx):
    return None if usd is None or fx is None else round(usd * fx, 5)


def answer_word(q: dict, answer) -> str | None:
    """The answer word of one quality line (0.4.1, home only): the line's own `answer` (a partner's
    pipeline may write it), else the plug-in's output under the task card's answer key. Only a word
    from the task card's labels counts; anything else, or no task card `answer`, gives None."""
    if answer is None or q.get("status", "ok") != "ok":
        return None
    key, labels = answer
    word = q.get("answer")
    if word is None and isinstance(q.get("output"), dict):
        word = q["output"].get(key)
    return word if isinstance(word, str) and word in labels else None


def results_line(meta, settings, case, q, recs, attacks, tgts, fx, partner, task_id, answer=None) -> dict:
    status = q.get("status", "ok")
    ok = status == "ok"
    split = q["split"]
    standin = q.get("standin", split in USES_LOCAL and settings.role("LOCAL").standin)
    tokens = q.get("tokens") or {}
    cost = q.get("cost_usd") or {}
    answers = case.get("answers", {})
    attack = []
    for a in attacks:
        for name, _, cands in tgts:
            n = len(cands)
            guesses = a["guesses"].get(name, [])
            right = str(answers.get(name))
            valid = a["valid"].get(name, False)
            attack.append({"attacker": a["attacker"], "target": name, "n_candidates": n, "valid": valid,
                           "hit_1": valid and guesses[:1] == [right],
                           "hit_3": (valid and right in guesses[:3]) if n >= 20 else None})
    cost_out = {"cloud_eur": eur(cost.get("cloud"), fx),
                "local_eur": None if standin else eur(cost.get("local"), fx),
                "standin_eur": eur(cost.get("local"), fx) if standin else None}
    if attacks:
        scoring = 0.0
        for a in attacks:
            scoring = None if scoring is None or a["cost_usd"] is None else scoring + a["cost_usd"]
        cost_out["scoring_eur"] = eur(scoring, fx)
    quality = {"units": q["units"], "correct": q["correct"] if ok else 0,
               "score": q["score"] if ok else 0.0, "passed": bool(q["passed"]) if ok else False,
               "method": meta.get("method", "rule")}
    if ok and q.get("confidence") is not None:                  # optional since 0.4
        quality["confidence"] = q["confidence"]
    word = answer_word(q, answer)
    if word is not None:                                         # optional since 0.4.1
        quality["answer"] = word
    line = {
        "contract": CONTRACT, "run_id": meta["run_id"], "partner": partner, "task_id": task_id,
        "case_id": q["case_id"], "variant": q["variant"], "split": split, "repeat": q["repeat"],
        "status": status, "standin": bool(standin),
        "quality": quality,
        "leak": leak(case.get("secrets", []), recs),
        "attack": attack,
        "rounds": max((r["round"] for r in recs), default=0), "cloud_messages": len(recs),
        "tokens": {"cloud_in": tokens.get("cloud_in", sum(r.get("tokens_in") or 0 for r in recs)),
                   "cloud_out": tokens.get("cloud_out"), "local_in": tokens.get("local_in"),
                   "local_out": tokens.get("local_out")},
        "cost": cost_out,
        "seconds": q.get("seconds"),
    }
    if q.get("seconds_local") is not None:                       # optional since 0.4
        line["seconds_local"] = q["seconds_local"]
    return line


# ---------------------------------------------------------- fact card, run file

def load_facts(path: Path) -> dict:
    return read_json(path) if path.exists() else {}


def call_lines(run_dir: Path, meta: dict, outbound: list, standin: list) -> list:
    """Every model call as a calls.jsonl line. A partner pipeline has no task calls in
    calls.jsonl, so they are taken from its outbound and stand-in logs."""
    lines = read_jsonl(run_dir / "calls.jsonl")
    if "task" not in meta:
        for zone, recs in (("cloud", outbound), ("local", standin)):
            for r in recs:
                lines.append({**{k: r[k] for k in ("case_id", "variant", "split", "repeat")}, "zone": zone,
                              "role": r["to"]["role"], "config_role": r["to"]["role"].upper(),
                              "model": r["to"]["model"], "provider": r["to"]["provider"],
                              "region": r["to"]["region"], "tokens_in": r.get("tokens_in") or 0,
                              "tokens_out": 0, "status": "ok", "standin": zone == "local"})
    return lines


NO_ANSWER = {"error": "none (call failed)", "refused": "none (call refused)"}


def call_totals(lines: list) -> list:
    """Totals per (zone, role, model, provider, region). A call that got no answer is counted too, since
    it was made, under the provider "none (call failed)" or "none (call refused)" and the region
    "none": no provider answered it, so none is named."""
    totals = {}
    for c in lines:
        status = c.get("status", "ok")
        k = (c["zone"], c["role"], c["model"],
             c["provider"] if status == "ok" else NO_ANSWER.get(status, f"none (call {status})"),
             c["region"] if status == "ok" else "none")
        t = totals.setdefault(k, {"zone": k[0], "role": k[1], "model": k[2], "provider": k[3], "region": k[4],
                                  "calls": 0, "tokens_in": 0, "tokens_out": 0})
        t["calls"] += 1
        t["tokens_in"] += c.get("tokens_in") or 0
        t["tokens_out"] += c.get("tokens_out") or 0
    return sorted(totals.values(), key=lambda t: (ROLE_ORDER.index(t["role"]) if t["role"] in ROLE_ORDER else 99,
                                                  t["model"], t["provider"]))


def facts_for(facts: dict, settings: Settings, config_role: str, role: str, model: str) -> dict:
    """The facts file entry for a called model, or {} (every fact `unknown`).

    The file has one entry per configured role (`attacker_a`, `local`, ...; else per contract role).
    An entry with a `model` key describes exactly that model id. An entry without one describes the
    model the settings name for that role now; it is never given to another model that was called
    under the same role (an attacker replaced during the run, say). When the settings name no model
    for the role (your own pipeline), the entry stands for whatever the role called."""
    f = facts.get(config_role.lower()) or facts.get(role) or {}
    if "model" in f:
        return f if f["model"] == model else {}
    now = configured_model(settings, config_role)
    return f if now is None or now == model else {}


def factcard(meta, settings, lines, outbound_units, cases, attacked, partner, task_id) -> dict:
    """One entry per (role, model). Observed: served_by and sees. The rest from the facts file.
    attacked: {attacker model: splits it has a scored attack on}. An attacker model with none (one
    that was stopped and replaced, or a run scored with --no-attack) is not listed; its calls stay in
    run.json's call totals."""
    facts = load_facts(settings.facts_path)
    entries = {}
    for c in lines:
        e = entries.setdefault((c["role"], c["model"]), {"config_role": c.get("config_role", ""), "zone": c["zone"],
                                                         "standin": bool(c.get("standin")), "served": {},
                                                         "splits": set()})
        e["splits"].add(c["split"])
        if c.get("status") == "ok":
            k = (c["provider"], c["region"])
            e["served"][k] = e["served"].get(k, 0) + 1
    # what each cloud role received, per split: harmless, plus sensitive where a secret was found
    sensitive = set()
    for key, recs in outbound_units.items():
        case = cases.get((key[0], key[1]), {})
        for role in {r["to"]["role"] for r in recs}:
            mine = [r for r in recs if r["to"]["role"] == role]
            if found_secrets(case.get("secrets", []), mine)[0]:
                sensitive.add((role, key[2]))
    models = []
    for (role, model), e in sorted(entries.items(), key=lambda kv: (ROLE_ORDER.index(kv[0][0])
                                                                    if kv[0][0] in ROLE_ORDER else 99, kv[0][1])):
        if role == "attacker" and not attacked.get(model):
            continue
        f = facts_for(facts, settings, e["config_role"], role, model)
        terms = f.get("served_by") or {}
        if role == "attacker":
            sees = {s: ["outbound_log", "candidates"] for s in sorted(attacked[model])}
        elif e["zone"] == "local":
            sees = {s: ["sensitive", "harmless"] for s in sorted(e["splits"])}
        else:
            sees = {s: (["sensitive", "harmless"] if (role, s) in sensitive else ["harmless"])
                    for s in sorted(e["splits"])}
        entry = {
            "role": role, "model": model, "model_version": f.get("model_version", "unknown"), "zone": e["zone"],
            "standin": e["standin"], "operator": f.get("operator", "unknown"),
            "operator_country": f.get("operator_country", "unknown"), "router": f.get("router", "unknown"),
            "served_by": [{"provider": p, "region": r, "calls": n,
                           **{t: terms.get(t, "unknown") for t in ("quantisation", "retention",
                                                                   "trains_on_inputs", "protection")}}
                          for (p, r), n in sorted(e["served"].items())],
            "weights": f.get("weights", "unknown"), "licence": f.get("licence", "unknown"),
            "self_hostable": f.get("self_hostable", "unknown"), "sees": sees,
            "sources": f.get("sources", []), "checked": f.get("checked", "unknown")}
        if e["zone"] == "local" and f.get("device"):              # device profiles, carried as they are
            entry["device"] = f["device"]
        models.append(entry)
    return {"contract": CONTRACT, "run_id": meta["run_id"], "partner": partner, "task_id": task_id,
            "models": models}


def run_file(meta, settings, results, card, lines, attackers, files, partner, task_id) -> dict:
    coverage = []
    for split in sorted({r["split"] for r in results}, key=lambda s: SPLITS.index(s) if s in SPLITS else 99):
        mine = [r for r in results if r["split"] == split]
        coverage.append({"split": split, "cases": len({r["case_id"] for r in mine}),
                         "variants": len({r["variant"] for r in mine}),
                         "repeats": len({r["repeat"] for r in mine}), "lines": len(mine)})
    stack = {"name": "split-scorecard-kit", "version": __version__}
    notes = []
    if meta.get("omp") or any(settings.role(a).backend == "omp" for a in attackers):
        notes.append(OMP_HARNESS_NOTE)
    if meta.get("codex") or any(settings.role(a).backend == "codex" for a in attackers):
        notes.append(CODEX_HARNESS_NOTE)
    used = {c.get("config_role") for c in lines}
    thinking = [f"{n.lower()} {settings.role(n).thinking}" for n in CONFIG_ROLES      # where the backend applies it
                if n in used and (settings.role(n).backend in ("omp", "codex")
                                  or "openrouter.ai" in (settings.role(n).base_url or ""))]
    if thinking:
        notes.append("thinking or reasoning setting per role: " + ", ".join(thinking))
    if notes:
        stack["note"] = "; ".join(notes)
    return {
        "contract": CONTRACT, "run_id": meta["run_id"], "partner": partner, "task_id": task_id,
        "date": date.today().isoformat(), "data_class": settings.data_class, "stack": stack,
        "coverage": coverage,
        "models": [{"role": m["role"], "model": m["model"]} for m in card["models"]],
        "prompts": [{"name": n, "sha256": h} for n, h in sorted(meta.get("prompts", {}).items())],
        "attackers": [{"model": settings.role(a).require_model(), "prompt_sha256": sha(ATTACK_PROMPT)}
                      for a in attackers],
        "judge": None,
        "calls": call_totals(lines),
        "fx": {"usd_to_eur": settings.usd_to_eur, "date": date.today().isoformat()},
        "files": files,
        "review": None,
    }


def file_hashes(run_dir: Path) -> dict:
    out = {}
    for key, name in (("taskcard_sha256", "taskcard.json"), ("results_sha256", "results.jsonl"),
                      ("factcard_sha256", "factcard.json"), ("outbound_sha256", "outbound.jsonl")):
        out[key] = file_sha(run_dir / name) if (run_dir / name).exists() else None
    return out


# ------------------------------------------------------------------ command

def score(settings: Settings, run_dir: Path, candidates_path: Path, no_attack: bool = False,
          cases_path: Path | None = None, taskcard_path: Path | None = None, canned=None,
          backoff_s: float = 2.0) -> int:
    meta = load_meta(run_dir)
    cases_path = Path(cases_path or meta.get("cases") or "")
    if not cases_path.is_file():
        raise ConfigError("no cases file: pass --cases (the run folder's meta.json has none)")
    cases = {(c["case_id"], c.get("variant", 1)): c for c in read_jsonl(cases_path)}
    candidates = read_json(candidates_path)
    tc_path = find_taskcard(run_dir, taskcard_path, [cases_path, candidates_path])
    taskcard = read_json(tc_path) if tc_path else None
    answer = answer_spec(taskcard)
    if tc_path and tc_path.resolve() != (run_dir / "taskcard.json").resolve():
        shutil.copyfile(tc_path, run_dir / "taskcard.json")
    task_id = candidates.get("task_id") or (taskcard or {}).get("task_id") or meta.get("task_id", "unknown")
    partner = settings.partner if settings.partner != "unknown" else (taskcard or {}).get("partner", "unknown")
    meta.update(cases=str(cases_path), candidates=str(candidates_path))
    save_meta(run_dir, meta)

    quality = latest(read_jsonl(run_dir / "quality.jsonl"))
    if not quality:
        raise ConfigError(f"{run_dir / 'quality.jsonl'} is empty: run the task first, or write it yourself")
    rescore(meta, cases, quality)
    outbound, standin = read_jsonl(run_dir / "outbound.jsonl"), read_jsonl(run_dir / "standin.jsonl")
    units = {k: v for k, v in group(outbound).items() if k in quality}
    tgts = targets(candidates, taskcard)

    attackers = []
    if not no_attack:
        attackers = [cfg.name for cfg in settings.attackers()]
        if not attackers:
            raise ConfigError("no attacker model: set ELFMO_ATTACKER_A_MODEL and ELFMO_ATTACKER_B_MODEL, "
                              "or score with --no-attack")
        if len(attackers) == 1:
            print("Warning: only one attacker model is set; the contract asks for two from different vendors")
        gw = Gateway(settings, run_dir, meta["run_id"], fake_rule=make_rule(None), canned=canned,
                     backoff_s=backoff_s)
        stopped = attack_all(gw, settings, run_dir, units, tgts)
        if stopped:
            print(f"Stopped: {stopped}")
            return 3
    attacks = {}
    for a in read_jsonl(run_dir / "attacks.jsonl"):
        if a["config_role"] in attackers and current_attack(settings, a) and unit_key(a) in quality:
            attacks.setdefault(unit_key(a), {})[a["config_role"]] = a

    fx = settings.usd_to_eur
    results = []
    for key, q in sorted(quality.items(), key=lambda kv: (SPLITS.index(kv[0][2]) if kv[0][2] in SPLITS else 99,
                                                           kv[0])):
        case = cases.get((key[0], key[1]))
        if case is None:
            raise ConfigError(f"quality line for unknown case {key[0]} variant {key[1]}")
        mine = [attacks[key][a] for a in attackers if a in attacks.get(key, {})]
        results.append(results_line(meta, settings, case, q, units.get(key, []), mine, tgts, fx, partner, task_id,
                                    answer))
    lines = call_lines(run_dir, meta, outbound, standin)
    attacked = {}                                   # attacker model -> splits it has a scored attack on
    for key, mine in attacks.items():
        for a in mine.values():
            attacked.setdefault(a["attacker"], set()).add(key[2])
    attackers = [a for a in attackers if configured_model(settings, a) in attacked]
    card = factcard(meta, settings, lines, units, cases, attacked, partner, task_id)
    write_text(run_dir / "results.jsonl", jsonl_text(results))
    write_text(run_dir / "factcard.json", json_text(card))
    runfile = run_file(meta, settings, results, card, lines, attackers, file_hashes(run_dir), partner, task_id)
    write_text(run_dir / "run.json", json_text(runfile))
    print(f"wrote results.jsonl ({len(results)} lines), factcard.json, run.json in {run_dir}")
    return 0
