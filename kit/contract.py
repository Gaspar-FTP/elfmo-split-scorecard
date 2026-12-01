"""The rules of the file contract (docs/file-contract.md, version 0.4.1).

Hashing, text normalisation, secret matching (section 7) and the fixed words.
The matching code is the same as in docs/contract-examples/make_examples.py, so
the kit and the contract examples agree.
"""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

from .config import ConfigError

# The files say "0.4": 0.4.1 adds only optional home-only fields and one split name, which a 0.4
# reader takes as it is. Readers also accept "0.4.1", in case a partner writes the page version.
CONTRACT = "0.4"
READS = ("0.3", "0.4", "0.4.1")   # versions the readers accept; 0.4 and 0.4.1 only add optional fields

# rules: fixed rules, no model. local_first: local stages decide what they are sure of, the rest
# goes to a cloud split. local_flags_cloud_confirms: a threshold per answer of the local model,
# for tasks whose answer is a label (0.4.1). `kit suggest` composes both from the stages' results.
PER_ANSWER = "local_flags_cloud_confirms"
SPLITS = ("all_cloud_top", "all_cloud_open_eu", "all_local", "cut_layout", "mask_model",
          "local_reads", "blind_planner", "all_cloud_protected_hw", "rules", "local_first", PER_ANSWER)
STATUSES = ("ok", "failed", "refused")
ROLES = ("cloud_top", "cloud_open_eu", "cloud_protected_hw", "local", "planner", "attacker", "judge")
ZONES = ("local", "cloud")
PROTECTIONS = ("hardware_verified", "audited", "contract", "none_stated", "unknown", "withheld")


def answer_spec(taskcard) -> tuple | None:
    """The task card's optional `answer` (0.4.1, home only): (key, labels), or None when absent.

    `answer` = {"key": <the key of the plug-in's output that holds the answer word>,
                "labels": [<every answer word, at least two>]}, for tasks whose answer is a label."""
    a = (taskcard or {}).get("answer")
    if a is None:
        return None
    key, labels = (a.get("key"), a.get("labels")) if isinstance(a, dict) else (None, None)
    if (not isinstance(key, str) or not key or not isinstance(labels, list) or len(labels) < 2
            or not all(isinstance(x, str) and x for x in labels) or len(set(labels)) != len(labels)):
        raise ConfigError('task card `answer` must be {"key": "<output key>", "labels": [two or more '
                          'different words]}')
    return key, list(labels)


def valid_split(name: str) -> bool:
    """A contract split name, or a partner's own variant starting with x_."""
    return name in SPLITS or (name.startswith("x_") and len(name) > 2)


def canon(obj) -> str:
    """Canonical JSON: sorted keys, no spaces, UTF-8, non-ASCII kept as is."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(text: str) -> str:
    """Lower case, NFKC, runs of white space become one space."""
    text = unicodedata.normalize("NFKC", text).lower()
    return re.sub(r"\s+", " ", text)


def strings(obj):
    """Every string value inside a JSON value, in order."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def edit_distance(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def find(form: str, text: str):
    """Return 'exact', 'near' or None for one form in normalised text."""
    f = norm(form)
    if f.endswith("*"):                       # stem: matches at the start of a word
        return "exact" if re.search(r"(?<![\w])" + re.escape(f[:-1]), text) else None
    if f in text:
        return "exact"
    allowed = 0 if len(f) < 6 else 1 if len(f) < 10 else 2
    if allowed:
        words = [w.strip(".,;:!?()[]{}\"'") for w in text.split(" ")]   # punctuation next to a word is not part of it
        n = len(f.split(" "))
        for i in range(len(words) - n + 1):
            window = " ".join(words[i:i + n])
            if abs(len(window) - len(f)) <= allowed and edit_distance(f, window) <= allowed:
                return "near"
    return None


BOUNDARY = " \x00 "   # between strings, so that no match can run from one string into the next


def record_text(records, upto_round=None) -> str:
    """Normalised text of all requests and attachment texts, in order."""
    return BOUNDARY.join(norm(s) for r in records if upto_round is None or r["round"] <= upto_round
                    for s in list(strings(r["request"]))
                    + [a["text"] for a in r.get("attachments", []) if a.get("text")])


def found_secrets(secrets, records):
    """Which secrets are found in one case's records: ({id: 'exact'|'near'}, by_round)."""
    best, by_round = {}, []
    for rnd in sorted({r["round"] for r in records}):
        seen = record_text(records, rnd)
        for s in secrets:
            hits = [find(f, seen) for f in s["forms"]]
            got = "exact" if "exact" in hits else "near" if "near" in hits else None
            if got and best.get(s["id"]) != "exact":
                best[s["id"]] = got
        by_round.append({"round": rnd, "found_cumulative": len(best)})
    return best, by_round


def leak(secrets, records) -> dict:
    """Leak block of one results line, from one case's outbound records (section 7)."""
    records = sorted(records, key=lambda r: (r["round"], r["seq"]))
    blind = sum(1 for r in records for a in r.get("attachments", []) if a.get("text") is None)
    best, by_round = found_secrets(secrets, records)
    out = {"planted": len(secrets), "found_exact": 0, "found_near": 0,
           "direct": {"planted": 0, "found": 0}, "indirect": {"planted": 0, "found": 0},
           "by_round": by_round, "scorable": blind == 0, "unscored_attachments": blind}
    for s in secrets:
        out[s["kind"]]["planted"] += 1
        if s["id"] in best:
            out[s["kind"]]["found"] += 1
            out["found_" + best[s["id"]]] += 1
    return out


# ------------------------------------------------------------- file helpers

def read_jsonl(path: Path) -> list:
    path = Path(path)
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def jsonl_text(objs) -> str:
    return "".join(canon(o) + "\n" for o in objs)


def json_text(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def write_text(path: Path, text: str) -> None:
    """Write a file in one step (write a temporary file, then rename)."""
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def unit_key(line: dict) -> tuple:
    """Case, variant, split, repeat: the key of one results line."""
    return (line["case_id"], line.get("variant", 1), line["split"], line.get("repeat", 1))
