"""Command line: python -m kit <command> ..."""
import argparse
import json
import sys
from pathlib import Path

from .config import ConfigError, load_settings
from .contract import read_json
from .score import find_taskcard


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m kit", description="Split Scorecard kit (file contract 0.4.1)")
    sub = p.add_subparsers(dest="command", required=True)

    r = sub.add_parser("run", help="run the task calls for every case and split")
    r.add_argument("--cases", required=True, type=Path)
    r.add_argument("--splits", required=True, help="comma-separated split names")
    r.add_argument("--run", default=Path("runs/latest"), type=Path, help="run folder (default runs/latest)")
    r.add_argument("--limit", type=int, help="only the first N cases")
    r.add_argument("--case-ids", help="comma-separated case ids")
    r.add_argument("--task", default="kit.tasks.structure_types", help="task plug-in module")
    r.add_argument("--repeats", type=int, default=1)
    r.add_argument("--retry-failed", action="store_true", help="run units again that failed")

    s = sub.add_parser("score", help="count leaks, run the attackers, write results, fact card, run file")
    s.add_argument("--run", default=Path("runs/latest"), type=Path)
    s.add_argument("--candidates", required=True, type=Path)
    s.add_argument("--no-attack", action="store_true")
    s.add_argument("--cases", type=Path, help="needed only when the run folder has no meta.json")
    s.add_argument("--taskcard", type=Path)

    h = sub.add_parser("share", help="pre-share check, then write the four shared files")
    h.add_argument("--run", default=Path("runs/latest"), type=Path)
    h.add_argument("--taskcard", type=Path)
    h.add_argument("--cases", type=Path)
    h.add_argument("--candidates", type=Path)

    c = sub.add_parser("scorecard", help="print and write scorecard.md")
    c.add_argument("--run", default=Path("runs/latest"), type=Path)

    f = sub.add_parser("fetch-reference", help="download the CO2data.fi material list extract")
    f.add_argument("--out", default=Path("data/reference/co2data_materials.json"), type=Path)

    e = sub.add_parser("examples", help="home only: what one case sent, leaked and answered")
    e.add_argument("--run", default=Path("runs/latest"), type=Path)
    e.add_argument("--case", required=True)

    g = sub.add_parser("suggest", help="home only: which splits meet the task card's requirements")
    g.add_argument("--run", default=Path("runs/latest"), type=Path, help="run folder with results.jsonl")
    g.add_argument("--taskcard", type=Path, help="task card with the requirements (default: the run's)")
    g.add_argument("--cases", type=Path, help="cases file (default: the run's meta.json)")
    g.add_argument("--facts", type=Path, help="facts file with local.device (default: the run's fact card)")
    g.add_argument("--out", type=Path, help="folder for suggest.json and suggest.md (default: the run folder)")
    g.add_argument("--alpha", type=float, default=0.05, help="error budget, shared over options x requirements")
    g.add_argument("--seed", type=int, default=7, help="seed of the half split")

    a = p.parse_args(argv)
    try:
        return dispatch(a)
    except (ConfigError, FileNotFoundError, json.JSONDecodeError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 2


def dispatch(a) -> int:
    if a.command == "fetch-reference":
        from .reference import fetch_reference
        return fetch_reference(a.out)
    if a.command == "scorecard":
        from .scorecard import scorecard
        return scorecard(a.run)
    if a.command == "examples":
        from .examples import examples
        return examples(a.run, a.case)
    if a.command == "suggest":
        from .suggest import suggest
        return suggest(a.run, a.taskcard, a.cases, a.facts, a.out, a.alpha, a.seed)
    if a.command == "share":
        from .share import share
        meta = read_json(a.run / "meta.json") if (a.run / "meta.json").exists() else {}
        cases = a.cases or meta.get("cases")
        candidates = a.candidates or meta.get("candidates")
        taskcard = find_taskcard(a.run, a.taskcard, [cases, candidates])
        if not (cases and candidates and taskcard):
            raise ConfigError("share needs the cases, candidates and task card: run score first, or pass "
                              "--cases, --candidates and --taskcard")
        return share(a.run, Path(taskcard), Path(cases), Path(candidates))
    settings = load_settings()
    if a.command == "run":
        from .runner import run
        return run(settings, a.cases, [x.strip() for x in a.splits.split(",") if x.strip()], a.run, a.task,
                   limit=a.limit, case_ids=a.case_ids.split(",") if a.case_ids else None,
                   repeats=a.repeats, retry_failed=a.retry_failed)
    from .score import score
    return score(settings, a.run, a.candidates, a.no_attack, a.cases, a.taskcard)
