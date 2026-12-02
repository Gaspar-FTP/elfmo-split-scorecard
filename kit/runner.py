"""`python -m kit run`: run the task calls for every case and split.

A unit is one (case, variant, split, repeat). Its log lines (outbound, stand-in,
gate, quality) are written together when it finishes, so a crash never leaves
half a unit in the logs. A unit that already finished is skipped on a rerun.
"""
import importlib
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from . import __version__
from .backends import Refused
from .config import ConfigError, Settings
from .contract import CONTRACT, PER_ANSWER, canon, jsonl_text, read_json, read_jsonl, sha, unit_key, write_text
from .fake import make_rule
from .gateway import CapReached, Gateway, UnitCtx
from .splits import MASK_SYSTEM, NEEDS, RUNNERS, USES_LOCAL



def load_task(name: str):
    task = importlib.import_module(name)
    task.setup()
    return task


def load_cases(path: Path) -> list:
    cases = read_jsonl(path)
    for c in cases:
        c.setdefault("variant", 1)
        if not isinstance(c.get("input", {}).get("text"), str):
            raise ConfigError(f"case {c.get('case_id')}: the runners need input.text (input type text)")
    return cases


def check_roles(settings: Settings, splits: list) -> None:
    """Fail before any call when a split needs a role that has no model or endpoint."""
    local = settings.role("LOCAL")
    if local.backend == "classifier":
        other = [s for s in splits if "LOCAL" in NEEDS[s] and s != "all_local"]
        if other:
            raise ConfigError(f"the classifier backend gives one answer per case, so it can play the local model "
                              f"only in all_local, not in {', '.join(other)}")
    for split in splits:
        for name in NEEDS[split]:
            cfg = settings.role(name)
            cfg.require_model()
            if cfg.backend == "openai" and not cfg.base_url:
                raise ConfigError(f"split {split} needs ELFMO_{name}_BASE_URL")


def case_task(task, case: dict):
    """The task as the runners use it for one case: a plug-in with for_case(case) may pick
    per-case prompts (for example by `input.form`); otherwise the plug-in itself."""
    return task.for_case(case) if hasattr(task, "for_case") else task


def prompt_hashes(task, cases: list) -> dict:
    """sha256 of every system prompt the run's cases use. The plug-in's default prompts keep their
    plain names (solve, read, ..., mask); another form's are named "<form>/<name>"."""
    out, seen = {}, set()
    for c in cases or [{}]:
        view = case_task(task, c)
        form = getattr(view, "form", None)
        if form in seen:
            continue
        seen.add(form)
        prefix = "" if form in (None, getattr(task, "DEFAULT_FORM", None)) else f"{form}/"
        named = dict(view.prompts())
        named["mask"] = getattr(view, "MASK_SYSTEM", MASK_SYSTEM)
        out.update({prefix + name: sha(text) for name, text in named.items()})
    return out


def write_meta(run_dir: Path, cases_path: Path, task, splits: list, settings: Settings,
               cases: list | None = None) -> dict:
    """meta.json (home): what the run folder holds. Kept across reruns."""
    path = run_dir / "meta.json"
    meta = read_json(path) if path.exists() else {
        "run_id": run_dir.name, "created": date.today().isoformat(), "kit_version": __version__,
        "task": task.__name__, "task_id": task.TASK_ID, "method": task.METHOD, "splits": []}
    if meta["task"] != task.__name__:
        raise ConfigError(f"{run_dir} was run with task {meta['task']}; use a new run folder")
    meta["cases"] = str(cases_path)
    meta["splits"] = sorted(set(meta["splits"]) | set(splits))
    meta["standin"] = settings.role("LOCAL").standin
    meta["omp"] = meta.get("omp", False) or any(settings.role(n).backend == "omp"
                                                 for s in splits for n in NEEDS[s])
    meta["prompts"] = prompt_hashes(task, cases)
    write_text(path, canon(meta) + "\n")
    return meta


def run_unit(gw: Gateway, task, case: dict, split: str, repeat: int, standin: bool) -> dict:
    """Run one unit; returns its log lines. CapReached is passed on and the unit is dropped."""
    ctx = UnitCtx(case["case_id"], case["variant"], split, repeat)
    t0 = time.monotonic()
    output, error, status = None, None, "ok"
    task = case_task(task, case)
    try:
        output = RUNNERS[split](gw, task, case, ctx)
    except CapReached:
        raise
    except Refused as e:
        status, error = "refused", str(e)
    except Exception as e:                            # the unit failed; the run goes on
        status, error = "failed", f"{type(e).__name__}: {e}"[:300]
    quality = task.score(case, output if status == "ok" else None)
    confidence = ctx.confidence if ctx.confidence is not None else quality.get("confidence")
    if status != "ok":
        quality.update(correct=0, score=0.0, passed=False)
        confidence = None
    line = {"contract": CONTRACT, **ctx.key(), "status": status,
            "standin": standin and split in USES_LOCAL,
            "units": quality["units"], "correct": quality["correct"], "score": quality["score"],
            "passed": quality["passed"], "confidence": confidence, "tokens": ctx.tokens,
            "cost_usd": {"cloud": ctx.cost_usd["cloud"], "local": ctx.cost_usd["local"]},
            "seconds": round(time.monotonic() - t0, 2), "seconds_local": round(ctx.seconds_local, 2),
            "rounds": ctx.rounds,
            "cloud_messages": len(ctx.outbound), "output": output, "detail": quality.get("detail"),
            "error": error}
    return {"outbound": ctx.outbound, "standin": ctx.standin, "gate": ctx.gate, "quality": [line]}


def run(settings: Settings, cases_path: Path, splits: list, run_dir: Path, task_name: str,
        limit: int | None = None, case_ids: list | None = None, repeats: int = 1,
        retry_failed: bool = False, canned: list | None = None, backoff_s: float = 2.0) -> int:
    """Returns 0 when every unit finished, 3 when the call cap stopped the run."""
    if "local_first" in splits:
        raise ConfigError("local_first is not run by `kit run`: run its stages (rules, all_local) and the "
                          "split that takes the unsure items (for example mask_model), then "
                          "`python -m kit suggest` composes local_first from their results")
    if PER_ANSWER in splits:
        raise ConfigError(f"{PER_ANSWER} is not run by `kit run`: run all_local (with a task card that declares "
                          "`answer`) and the split that confirms the items sent up (for example mask_model), "
                          f"then `python -m kit suggest` composes {PER_ANSWER} from their results")
    unknown = [s for s in splits if s not in RUNNERS]
    if unknown:
        raise ConfigError(f"unknown split(s): {', '.join(unknown)}; the kit runs {', '.join(RUNNERS)}")
    check_roles(settings, splits)
    task = load_task(task_name)
    if "rules" in splits and not hasattr(task, "rules_answer"):
        raise ConfigError(f"split rules needs rules_answer(text) in the task plug-in {task_name}")
    cases = load_cases(cases_path)
    if case_ids:
        cases = [c for c in cases if c["case_id"] in case_ids]
    if limit:
        keep = list(dict.fromkeys(c["case_id"] for c in cases))[:limit]
        cases = [c for c in cases if c["case_id"] in keep]
    run_dir.mkdir(parents=True, exist_ok=True)
    meta = write_meta(run_dir, cases_path, task, splits, settings, cases)

    done = {}
    for q in read_jsonl(run_dir / "quality.jsonl"):
        done[unit_key(q)] = q["status"]
    todo = [(c, s, r) for c in cases for s in splits for r in range(1, repeats + 1)
            if (c["case_id"], c["variant"], s, r) not in done
            or (retry_failed and done[(c["case_id"], c["variant"], s, r)] != "ok")]
    print(f"{len(todo)} unit(s) to run, {len(cases) * len(splits) * repeats - len(todo)} already done")

    gw = Gateway(settings, run_dir, meta["run_id"], fake_rule=make_rule(task), canned=canned, backoff_s=backoff_s)
    lock = threading.Lock()
    stopped = None
    with ThreadPoolExecutor(max_workers=settings.concurrency) as pool:
        futures = {pool.submit(run_unit, gw, task, c, s, r, settings.role("LOCAL").standin): (c, s, r)
                   for c, s, r in todo}
        for fut in as_completed(futures):
            c, s, r = futures[fut]
            if fut.cancelled():
                continue
            try:
                lines = fut.result()
            except CapReached as e:
                stopped = str(e)
                for f in futures:
                    f.cancel()
                continue
            with lock:
                for name, rows in lines.items():
                    if rows:
                        with (run_dir / f"{name}.jsonl").open("a", encoding="utf-8") as fh:
                            fh.write(jsonl_text(rows))
            q = lines["quality"][0]
            print(f"{c['case_id']} v{c['variant']} {s} r{r}: {q['status']}, {q['correct']}/{q['units']} "
                  f"correct, {q['seconds']} s")
    if stopped:
        print(f"Stopped: {stopped}")
        return 3
    return 0
