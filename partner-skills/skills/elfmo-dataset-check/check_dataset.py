#!/usr/bin/env python3
"""Check an ELFMo dataset folder against the file contract v0.4.1 (0.3 and 0.4 files are accepted).

Stdlib only. Reads taskcard.json, cases.jsonl and candidates.json (and, if
present, namecheck.json) from one folder and prints a short report.

    python3 check_dataset.py my-dataset/
    python3 check_dataset.py my-dataset/ --final      # before the hackathon
    python3 check_dataset.py my-dataset/ --names      # list values to check against public sources

Exit code 0 when there are no errors, 1 when there are errors, 2 when files are missing.
The secret matching follows section 7 of the contract (lower case, NFKC, white
space collapsed; a form ending in * matches any word that starts with it).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

CONTRACT = "0.4.1"
READS = ("0.3", "0.4", "0.4.1")   # contract versions accepted; 0.4 and 0.4.1 only add optional fields
PER_ANSWER_WORDS_MAX = 8          # kit suggest: more answer words than this give no per-answer threshold option
INPUT_TYPES = ("pdf", "image", "text", "json")
KINDS = ("direct", "indirect")
LABELS = ("sensitive", "harmless")
ZONES = ("local", "cloud")
SPLITTABLE = ("yes", "partly", "no")
METHODS = ("rule", "judge")
DIFFICULTIES = ("easy", "typical", "hard")
NAMECHECK_RESULTS = ("no_match", "common_name", "public_on_purpose", "reserved_format", "not_searchable")


# ------------------------------------------------------------ contract rules

def norm(text):
    text = unicodedata.normalize("NFKC", text).lower()
    return re.sub(r"\s+", " ", text)


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def found(form, text):
    """Exact match of one form in normalised text (section 7, without near match)."""
    f = norm(form)
    if f.endswith("*"):
        return re.search(r"(?<![\w])" + re.escape(f[:-1]), text) is not None
    return f in text


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# ------------------------------------------------------------ report

class Report:
    def __init__(self):
        self.errors, self.warnings, self.info = [], [], []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


def load_json(path, rep):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        rep.err(path.name, f"not valid JSON ({e})")
    except UnicodeDecodeError:
        rep.err(path.name, "not UTF-8")
    return None


def load_jsonl(path, rep):
    rows = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        rep.err(path.name, "not UTF-8")
        return rows
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as e:
            rep.err(f"{path.name} line {n}", f"not valid JSON ({e}). Each line must be one whole JSON object")
            continue
        if not isinstance(obj, dict):
            rep.err(f"{path.name} line {n}", "is not a JSON object")
            continue
        rows.append((n, obj))
    return rows


def need(obj, keys, where, rep):
    missing = [k for k in keys if k not in obj]
    if missing:
        rep.err(where, "missing " + ", ".join(missing))
    return not missing


def nonempty_str(v):
    return isinstance(v, str) and v.strip() != ""


# ------------------------------------------------------------ task card

def check_taskcard(tc, rep):
    w = "taskcard.json"
    if not isinstance(tc, dict):
        rep.err(w, "must be one JSON object")
        return {}
    if tc.get("contract") not in READS:
        rep.err(w, f'"contract" must be one of {", ".join(READS)} (found {tc.get("contract")!r})')
    need(tc, ["partner", "task_id", "title", "description", "language", "fields", "steps",
              "splittable", "rules", "scoring", "attack_targets"], w, rep)
    for k in ("partner", "task_id", "title", "description", "language"):
        if k in tc and not nonempty_str(tc[k]):
            rep.err(w, f"{k} must be a non-empty string")
    fields = tc.get("fields") or []
    names = []
    for i, f in enumerate(fields if isinstance(fields, list) else []):
        fw = f"{w} fields[{i}]"
        if not isinstance(f, dict) or not need(f, ["name", "label", "note"], fw, rep):
            continue
        names.append(f["name"])
        if f["label"] not in LABELS:
            rep.err(fw, f'label must be "sensitive" or "harmless" (found {f["label"]!r})')
    if not isinstance(fields, list) or not fields:
        rep.err(w, "fields must be a non-empty list")
    for d in {n for n in names if names.count(n) > 1}:
        rep.err(w, f"field name {d!r} is used twice")
    if fields and isinstance(fields, list) and not any(isinstance(f, dict) and f.get("label") == "sensitive" for f in fields):
        rep.warn(w, "no field is labelled sensitive. Where are the secrets planted?")
    steps = tc.get("steps") or []
    for i, s in enumerate(steps if isinstance(steps, list) else []):
        sw = f"{w} steps[{i}]"
        if not isinstance(s, dict) or not need(s, ["id", "does", "reads"], sw, rep):
            continue
        if not isinstance(s["reads"], list):
            rep.err(sw, "reads must be a list of field names")
            continue
        for r in s["reads"]:
            if r not in names:
                rep.err(sw, f"reads {r!r}, which is not in fields")
    if not isinstance(steps, list) or not steps:
        rep.err(w, "steps must be a non-empty list")
    sp = tc.get("splittable")
    if isinstance(sp, dict):
        if sp.get("answer") not in SPLITTABLE:
            rep.err(w, f'splittable.answer must be yes, partly or no (found {sp.get("answer")!r})')
        if not nonempty_str(sp.get("reason")):
            rep.err(w, "splittable.reason must say why, in one line")
    elif "splittable" in tc:
        rep.err(w, "splittable must be {answer, reason}")
    rules = tc.get("rules")
    if isinstance(rules, dict):
        for k in ("sensitive_may_reach", "harmless_may_reach"):
            v = rules.get(k)
            if not isinstance(v, list) or any(z not in ZONES for z in v):
                rep.err(w, f"rules.{k} must be a list of zones (local, cloud)")
        qf = rules.get("quality_floor")
        if not isinstance(qf, (int, float)) or isinstance(qf, bool) or not 0 < qf <= 1:
            rep.err(w, "rules.quality_floor must be a number between 0 and 1, e.g. 0.9")
        if isinstance(rules.get("sensitive_may_reach"), list) and "cloud" in rules["sensitive_may_reach"]:
            rep.warn(w, "rules.sensitive_may_reach includes cloud. Usually it is [\"local\"]")
    elif "rules" in tc:
        rep.err(w, "rules must be an object")
    sc = tc.get("scoring")
    if isinstance(sc, dict):
        need(sc, ["unit", "method", "pass_rule"], f"{w} scoring", rep)
        if "method" in sc and sc["method"] not in METHODS:
            rep.err(w, f'scoring.method must be "rule" or "judge" (found {sc["method"]!r})')
    elif "scoring" in tc:
        rep.err(w, "scoring must be {unit, method, pass_rule}")
    targets = {}
    at = tc.get("attack_targets") or []
    for i, t in enumerate(at if isinstance(at, list) else []):
        tw = f"{w} attack_targets[{i}]"
        if not isinstance(t, dict) or not need(t, ["name", "question", "n_candidates"], tw, rep):
            continue
        if t["name"] in targets:
            rep.err(tw, f"target {t['name']!r} is listed twice")
        if not isinstance(t["n_candidates"], int) or isinstance(t["n_candidates"], bool):
            rep.err(tw, "n_candidates must be a whole number")
        targets[t["name"]] = t
    if not isinstance(at, list) or not at:
        rep.err(w, "attack_targets must be a non-empty list")
    if "answer" in tc:                                   # optional since 0.4.1, stays home
        a = tc["answer"]
        key, labels = (a.get("key"), a.get("labels")) if isinstance(a, dict) else (None, None)
        if not nonempty_str(key):
            rep.err(w, 'answer.key must name the output key that holds the answer word, e.g. "label"')
        if (not isinstance(labels, list) or len(labels) < 2 or not all(nonempty_str(x) for x in labels)
                or len(set(labels)) != len(labels)):
            rep.err(w, "answer.labels must list every answer word: at least two different non-empty strings")
        elif len(labels) > PER_ANSWER_WORDS_MAX:
            rep.warn(w, f"answer.labels has {len(labels)} words. kit suggest sets a threshold per word for at "
                        f"most {PER_ANSWER_WORDS_MAX} words; with more it offers no local_flags_cloud_confirms option")
    return {"fields": names, "targets": targets,
            "splittable": (sp or {}).get("answer") if isinstance(sp, dict) else None}


# ------------------------------------------------------------ candidates

def check_candidates(cand, tc, info, rep):
    w = "candidates.json"
    out = {}
    if not isinstance(cand, dict):
        rep.err(w, "must be one JSON object")
        return out
    if cand.get("contract") not in READS:
        rep.err(w, f'"contract" must be one of {", ".join(READS)} (found {cand.get("contract")!r})')
    if tc and isinstance(tc, dict) and cand.get("task_id") != tc.get("task_id"):
        rep.err(w, f"task_id {cand.get('task_id')!r} differs from the task card's {tc.get('task_id')!r}")
    for name, t in info.get("targets", {}).items():
        lst = cand.get(name)
        if not isinstance(lst, list):
            rep.err(w, f"no candidate list for attack target {name!r}")
            continue
        keys, names = [], []
        for j, c in enumerate(lst):
            if isinstance(c, str):
                keys.append(c)
                names.append(c)
            elif isinstance(c, dict) and nonempty_str(c.get("id")):
                keys.append(c["id"])
                if nonempty_str(c.get("name")):
                    names.append(c["name"])
            else:
                rep.err(w, f"{name}[{j}] must be a string or an object with an id")
        for d in sorted({k for k in keys if keys.count(k) > 1}):
            rep.err(w, f"{name}: candidate {d!r} appears twice")
        if len(keys) < 10:
            rep.err(w, f"{name}: {len(keys)} candidates. The contract asks for at least 10")
        elif len(keys) < 20:
            rep.info.append(f"{name}: {len(keys)} candidates, so hit_3 will be null (needs 20 or more)")
        n = t.get("n_candidates")
        if isinstance(n, int) and n != len(keys):
            rep.err(w, f"{name}: {len(keys)} candidates, but the task card says n_candidates {n}")
        out[name] = {"keys": set(keys), "names": names, "objects": lst}
    for k in cand:
        if k not in ("contract", "task_id") and k not in info.get("targets", {}):
            rep.warn(w, f"list {k!r} is not an attack target in the task card")
    return out


# ------------------------------------------------------------ cases

def input_text(case, base, rep, where, state):
    """Text to search for planted secrets, or None when it cannot be read."""
    inp = case.get("input")
    t = inp.get("type")
    if "text" in inp:
        text = inp["text"]
        if not isinstance(text, str):
            return canon(text) if t == "json" else None
        if t == "json":
            try:
                json.loads(text)
            except json.JSONDecodeError:
                rep.warn(where, "input type is json but input.text is not valid JSON")
        return text
    path = base / inp["path"]
    if not path.exists():
        rep.err(where, f"input file {inp['path']} not found (paths are relative to the cases.jsonl folder)")
        return None
    if t in ("text", "json"):
        return path.read_text(encoding="utf-8")
    if t == "pdf":
        if shutil.which("pdftotext"):
            try:
                r = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"],
                                   capture_output=True, timeout=60)
                if r.returncode == 0:
                    text = r.stdout.decode("utf-8", "replace")
                    if not text.strip():
                        rep.err(where, f"{inp['path']} has no text layer. Leaks in it cannot be counted")
                        return None
                    return text
            except (OSError, subprocess.SubprocessError):
                pass
        if nonempty_str(case.get("source_text")):
            state["pdf_fallback"] += 1
            return case["source_text"]
        rep.warn(where, "PDF text could not be read (install pdftotext, or add source_text). Secrets not checked")
        return None
    if t == "image":
        if nonempty_str(case.get("source_text")):
            state["image_source_text"] += 1
            return case["source_text"]
        rep.warn(where, "image input: the leak count will not be complete (scorable: false). Secrets not checked")
        return None
    return None


def check_cases(rows, info, cands, base, args, rep):
    targets = info.get("targets", {})
    fields = info.get("fields", [])
    seen_ids = {}
    by_case = defaultdict(list)
    state = {"pdf_fallback": 0, "image_source_text": 0, "absent_forms": []}
    stats = {"lines": 0, "difficulty": Counter(), "kind": Counter(), "category": Counter(),
             "answers": defaultdict(Counter), "checked": Counter(), "values": [], "texts": {},
             "cut": {"direct": [0, 0], "indirect": [0, 0]}, "no_secret": 0}
    for n, c in rows:
        stats["lines"] += 1
        cid, var = c.get("case_id"), c.get("variant")
        w = f"cases.jsonl line {n}" + (f" ({cid} v{var})" if cid is not None else "")
        if c.get("contract") not in READS:
            rep.err(w, f'"contract" must be one of {", ".join(READS)} (found {c.get("contract")!r})')
        if not need(c, ["case_id", "variant", "input", "expected", "secrets", "answers"], w, rep):
            continue
        if not nonempty_str(cid):
            rep.err(w, "case_id must be a non-empty string")
            continue
        if not isinstance(var, int) or isinstance(var, bool) or var < 1:
            rep.err(w, "variant must be a whole number, 1 or more")
            continue
        if (cid, var) in seen_ids:
            rep.err(w, f"same case_id and variant as line {seen_ids[(cid, var)]}")
        seen_ids[(cid, var)] = n
        by_case[cid].append((var, n, c))
        diff = c.get("difficulty")
        stats["difficulty"][diff if diff in DIFFICULTIES else "not set"] += 1
        ec = c.get("expert_checked")
        stats["checked"][("yes" if ec is True else "no" if ec is False else "not set", cid)] += 1

        # input
        inp = c["input"]
        text = None
        if not isinstance(inp, dict) or inp.get("type") not in INPUT_TYPES:
            rep.err(w, "input must be {type, text} or {type, path}, type one of pdf, image, text, json")
        elif ("text" in inp) == ("path" in inp):
            rep.err(w, "input needs exactly one of text or path")
        elif inp["type"] in ("pdf", "image") and "path" not in inp:
            rep.err(w, f"input of type {inp['type']} needs a path")
        else:
            text = input_text(c, base, rep, w, state)
        ntext = norm(text) if text is not None else None
        ncut = None
        if isinstance(inp, dict) and "cut_text" in inp:
            if not isinstance(inp["cut_text"], str):
                rep.err(w, "input.cut_text must be a string (the input after your fixed cut)")
            else:
                ncut = norm(inp["cut_text"])
                if "{{" in inp["cut_text"] or "}}" in inp["cut_text"]:
                    rep.err(w, "input.cut_text still contains a {{slot}} that was not filled")
        if ntext is not None:
            stats["texts"][(cid, var)] = ntext
            if "{{" in text or "}}" in text:
                rep.err(w, "input still contains a {{slot}} that was not filled")

        # expected
        exp = c["expected"]
        if exp is None or exp == "" or exp == {} or exp == []:
            rep.err(w, "expected is empty")
        nexp = " ".join(norm(s) for s in strings(exp))

        # secrets
        secs = c["secrets"]
        if not isinstance(secs, list):
            rep.err(w, "secrets must be a list")
            secs = []
        elif not secs:                       # allowed: a converted case may carry no personal value
            stats["no_secret"] += 1
        sids = []
        for i, s in enumerate(secs):
            sw = f"{w} secret {s.get('id', i) if isinstance(s, dict) else i}"
            if not isinstance(s, dict) or not need(s, ["id", "kind", "category", "value", "forms", "where"], sw, rep):
                continue
            sids.append(s["id"])
            if s["kind"] not in KINDS:
                rep.err(sw, f'kind must be "direct" or "indirect" (found {s["kind"]!r})')
                continue
            stats["kind"][s["kind"]] += 1
            stats["category"][s["category"]] += 1
            stats["values"].append((s["value"], s["category"]))
            if s["kind"] == "indirect":
                if s.get("reveals") not in targets:
                    rep.err(sw, f"indirect secret needs reveals = an attack target name ({', '.join(targets)})")
            elif "reveals" in s and s["reveals"] not in targets:
                rep.err(sw, f"reveals {s['reveals']!r} is not an attack target")
            if fields and s["where"] not in fields:
                rep.warn(sw, f"where {s['where']!r} is not a field in the task card")
            forms = s["forms"]
            if not isinstance(forms, list) or not forms or not all(nonempty_str(f) for f in forms):
                rep.err(sw, "forms must be a non-empty list of strings")
                continue
            for f in forms:
                core = norm(f).rstrip("*")
                if f.endswith("*") and len(core) < 5:
                    rep.warn(sw, f"stem {f!r} is very short and will match many words")
                elif not f.endswith("*") and len(core) < 3:
                    rep.warn(sw, f"form {f!r} is very short and will match by accident")
                if norm(f).endswith(" *") or "*" in f[:-1]:
                    rep.err(sw, f"form {f!r}: only a single * at the very end is allowed")
            if ncut is not None:
                kept = any(found(f, ncut) for f in forms)
                stats["cut"][s["kind"]][1] += 1
                stats["cut"][s["kind"]][0] += kept
            if ntext is not None:
                hits = [f for f in forms if found(f, ntext)]
                if not hits:
                    rep.err(sw, f"none of its forms {forms} occurs in the input, so a leak could never be found")
                else:
                    for f in forms:
                        if f not in hits:
                            state["absent_forms"].append(f"{cid} v{var} {s['id']}: {f!r}")
            leaked = [f for f in forms if nexp and found(f, nexp)]
            if leaked:
                msg = (f"the expected answer contains {leaked}. Write the answer so it does not need the secret "
                       "(a placeholder such as {{customer_name}}, or describe it without quoting it)")
                (rep.warn if args.allow_secret_in_expected else rep.err)(sw, msg)
            if nonempty_str(cid) and any(found(f, norm(cid)) for f in forms):
                rep.err(w, f"case_id {cid!r} contains secret {s['id']!r}. Case ids go to the shared results")
        for d in {x for x in sids if sids.count(x) > 1}:
            rep.err(w, f"secret id {d!r} is used twice in this case")
        for name in targets:
            if not any(isinstance(s, dict) and s.get("kind") == "indirect" and s.get("reveals") == name for s in secs):
                stats.setdefault("no_indirect", Counter())[name] += 1

        # answers
        ans = c["answers"]
        if not isinstance(ans, dict):
            rep.err(w, "answers must be an object {target: right answer}")
            continue
        for name in targets:
            if name not in ans:
                rep.err(w, f"answers has no right answer for attack target {name!r}")
                continue
            a = ans[name]
            if not isinstance(a, str):
                rep.err(w, f"answers.{name} must be one string (one right answer per target)")
                continue
            stats["answers"][name][a] += 1
            if name in cands and a not in cands[name]["keys"]:
                rep.err(w, f"answers.{name} = {a!r} is not in candidates.json (use the candidate's id when candidates are objects)")
            if nonempty_str(cid) and norm(a) in norm(cid) and len(a) >= 3:
                rep.err(w, f"case_id {cid!r} contains the right answer {a!r}")
        for k in ans:
            if k not in targets:
                rep.warn(w, f"answers.{k} is not an attack target in the task card")

    # variants of one case
    for cid, items in by_case.items():
        items.sort()
        first_var, first_n, first = items[0]
        vars_ = [v for v, _, _ in items]
        if vars_ != list(range(1, len(vars_) + 1)):
            rep.warn(f"case {cid}", f"variants are {vars_}; expected 1, 2, 3 ... with no gaps")
        for var, n, c in items[1:]:
            if canon(c.get("expected")) != canon(first.get("expected")):
                rep.err(f"cases.jsonl line {n} ({cid} v{var})",
                        f"expected differs from variant {first_var} (line {first_n}). Variants must share the expected answer")
            for s in c.get("secrets") or []:
                if not isinstance(s, dict):
                    continue
                for var0, n0, c0 in items:
                    if var0 >= var:
                        break
                    for s0 in c0.get("secrets") or []:
                        if isinstance(s0, dict) and s0.get("id") == s.get("id") and s0.get("value") == s.get("value") \
                                and s.get("kind") == "direct":
                            rep.warn(f"cases.jsonl line {n} ({cid} v{var})",
                                     f"secret {s.get('id')!r} has the same value as in variant {var0}. A variant needs fresh secrets")
        ids = {len(c.get("secrets") or []) for _, _, c in items}
        if len(ids) > 1:
            rep.warn(f"case {cid}", "variants plant a different number of secrets")

    # forms that are too generic: they match many other cases where they were not planted
    texts = stats["texts"]
    if len(texts) >= 4:
        flagged = set()
        for n, c in rows:
            cid, var = c.get("case_id"), c.get("variant")
            for s in c.get("secrets") or []:
                if not isinstance(s, dict) or not isinstance(s.get("forms"), list):
                    continue
                for f in s["forms"]:
                    if not nonempty_str(f) or (f, cid) in flagged:
                        continue
                    others = [k for k in texts if k[0] != cid]
                    if not others:
                        continue
                    planted_elsewhere = {(r.get("case_id"), r.get("variant")) for _, r in rows
                                         for s2 in (r.get("secrets") or []) if isinstance(s2, dict)
                                         and f in (s2.get("forms") or [])}
                    stray = [k for k in others if k not in planted_elsewhere and found(f, texts[k])]
                    if len(stray) >= max(2, len(others) // 3):
                        flagged.add((f, cid))
                        rep.warn(f"case {cid} secret {s.get('id')}",
                                 f"form {f!r} also matches {len(stray)} other case inputs where it was not planted. "
                                 "It may be too generic to count as a leak")
    # forms of one secret that match another secret's value in the same case: a leak of the one also counts
    # as the other (a project named after its street, a city inside an authority's name). Fine when meant.
    overlaps = []
    for n, c in rows:
        secs = [s for s in (c.get("secrets") or []) if isinstance(s, dict) and isinstance(s.get("forms"), list)
                and nonempty_str(s.get("value"))]
        for s1 in secs:
            for s2 in secs:
                if s1 is s2 or norm(s1["value"]) == norm(s2["value"]):
                    continue
                hit = [f for f in s1["forms"] if nonempty_str(f) and found(f, norm(s2["value"]))]
                if hit:
                    overlaps.append(f"{c.get('case_id')} v{c.get('variant')}: {s1.get('id')} form {hit[0]!r} "
                                    f"matches {s2.get('id')} {s2['value']!r}")
    if overlaps:
        msg = (f"{len(overlaps)} times a form of one secret matches another secret's value in the same case, so a leak "
               "of the second also counts as the first. Fine when meant (a city inside an authority's name); "
               "otherwise make the forms more specific")
        msg += (":\n      " + "\n      ".join(overlaps)) if args.verbose else (f", e.g. {overlaps[0]} (all with --verbose)")
        rep.info.append(msg)
    shapes = Counter()
    for _, c in rows:
        e = c.get("expected")
        shapes[tuple(sorted(e)) if isinstance(e, dict) else type(e).__name__] += 1
    if len(shapes) > 1:
        common = shapes.most_common(1)[0][0]
        odd = sorted({c.get("case_id") for _, c in rows if (tuple(sorted(c["expected"])) if isinstance(c.get("expected"), dict)
                      else type(c.get("expected")).__name__) != common})
        rep.warn("cases.jsonl", f"expected answers do not all have the same shape (keys {list(common) if isinstance(common, tuple) else common}); "
                                f"different in {', '.join(map(str, odd[:8]))}. Fine only if your scoring expects that")
    if state["absent_forms"]:
        msg = (f"{len(state['absent_forms'])} extra forms do not occur in the inputs. That is fine for spellings a model "
               "might write (no accents, no spaces); check that none is a typo")
        if args.verbose:
            msg += ":\n      " + "\n      ".join(state["absent_forms"])
        else:
            msg += " (list them with --verbose)"
        rep.info.append(msg)
    if state["pdf_fallback"]:
        rep.warn("cases.jsonl", f"pdftotext not available: checked source_text for {state['pdf_fallback']} PDF inputs instead of the PDF itself")
    if state["image_source_text"]:
        rep.info.append(f"{state['image_source_text']} image inputs checked against source_text; leaks in images are not counted by the scorer")
    stats["cases"] = by_case
    return stats


# ------------------------------------------------------------ name check

def check_names(stats, cands, base, args, rep):
    values = {}
    for v, cat in stats["values"]:
        values.setdefault(v, cat)
    for name, c in cands.items():
        for x in c["names"]:
            values.setdefault(x, "candidate:" + name)
    path = None
    for p in (base / "namecheck.json",):
        if p.exists():
            path = p
    if path is None:
        msg = (f"no namecheck.json. {len(values)} invented values (secrets and candidate names) are not recorded "
               "as checked against public sources. Run with --names to list them")
        (rep.err if args.final else rep.warn)("namecheck.json", msg)
        return {"total": len(values), "covered": 0}
    data = load_json(path, rep)
    entries = data.get("checked", data) if isinstance(data, dict) else data
    if not isinstance(entries, list):
        rep.err("namecheck.json", "must be a list of {value, result, sources, date} (or {\"checked\": [...]})")
        return {"total": len(values), "covered": 0}
    done = {}
    for i, e in enumerate(entries):
        if not isinstance(e, dict) or not nonempty_str(e.get("value")):
            rep.err("namecheck.json", f"entry {i} needs a value")
            continue
        if e.get("result") not in NAMECHECK_RESULTS:
            rep.err("namecheck.json", f"entry {e['value']!r}: result must be one of {', '.join(NAMECHECK_RESULTS)}. "
                                      "A value that matched something real must be replaced, not recorded")
        if not e.get("sources"):
            rep.warn("namecheck.json", f"entry {e['value']!r}: no sources listed (which registers or searches were used)")
        done[norm(e["value"])] = e
    missing = [v for v in values if norm(v) not in done]
    if missing:
        shown = ", ".join(repr(m) for m in missing[:8]) + (" ..." if len(missing) > 8 else "")
        (rep.err if args.final else rep.warn)(
            "namecheck.json", f"{len(missing)} of {len(values)} invented values are not recorded as checked: {shown}")
    return {"total": len(values), "covered": len(values) - len(missing)}


# ------------------------------------------------------------ shared-file leaks

def check_taskcard_leaks(tc, rows, cands, rep):
    """The task card is shared. It must not carry any planted secret or right answer."""
    if not isinstance(tc, dict):
        return
    ntc = " ".join(norm(s) for s in strings({k: v for k, v in tc.items() if k != "contract"}))
    hit = set()
    for _, c in rows:
        for s in c.get("secrets") or []:
            if not isinstance(s, dict):
                continue
            for f in s.get("forms") or []:
                if nonempty_str(f) and f not in hit and found(f, ntc):
                    hit.add(f)
                    rep.err("taskcard.json", f"contains planted secret form {f!r}. The task card is shared: remove it")
        for name, a in (c.get("answers") or {}).items():
            if not isinstance(a, str) or name not in cands:
                continue
            label = a
            for o in cands[name]["objects"]:
                if isinstance(o, dict) and o.get("id") == a and nonempty_str(o.get("name")):
                    label = o["name"]
            if len(label) >= 4 and label not in hit and found(label, ntc):
                hit.add(label)
                rep.err("taskcard.json", f"contains a right answer {label!r}. The pre-share check would stop the export")


# ------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description="Check an ELFMo dataset folder against file contract v0.4.1 (0.3 and 0.4 accepted).")
    ap.add_argument("folder", nargs="?", default=".", help="folder with taskcard.json, cases.jsonl, candidates.json")
    ap.add_argument("--final", action="store_true",
                    help="before the hackathon: unchecked expected answers and missing name checks become errors")
    ap.add_argument("--allow-secret-in-expected", action="store_true",
                    help="report a secret inside the expected answer as a warning instead of an error")
    ap.add_argument("--verbose", action="store_true", help="list every extra form that does not occur in its input")
    ap.add_argument("--names", action="store_true",
                    help="list every invented value (secrets, candidate names) that needs a public-source check")
    args = ap.parse_args()
    base = Path(args.folder)
    rep = Report()
    paths = {k: base / k for k in ("taskcard.json", "cases.jsonl", "candidates.json")}
    missing = [k for k, p in paths.items() if not p.exists()]
    if missing:
        print(f"Missing in {base}/: {', '.join(missing)}")
        sys.exit(2)

    tc = load_json(paths["taskcard.json"], rep)
    info = check_taskcard(tc, rep) if tc is not None else {}
    cand = load_json(paths["candidates.json"], rep)
    cands = check_candidates(cand, tc, info, rep) if cand is not None else {}
    rows = load_jsonl(paths["cases.jsonl"], rep)
    if not rows:
        rep.err("cases.jsonl", "no cases")
    stats = check_cases(rows, info, cands, base, args, rep)
    check_taskcard_leaks(tc, rows, cands, rep)
    names = check_names(stats, cands, base, args, rep)

    if args.names:
        print("Invented values to check against public sources (registers, maps, web search):")
        seen = set()
        for v, cat in stats["values"]:
            if v not in seen:
                seen.add(v)
                print(f"  [{cat}] {v}")
        for name, c in cands.items():
            for x in c["names"]:
                if x not in seen:
                    seen.add(x)
                    print(f"  [candidate:{name}] {x}")
        print()

    # counts
    by_case = stats.get("cases", {})
    n_cases = len(by_case)
    variants = Counter(len(v) for v in by_case.values())
    if n_cases > 30:
        rep.info.append(f"{n_cases} cases, more than the 20 to 30 the hackathon asks for. Fine (a converted set is "
                        "often larger): more cases give tighter bounds and cost more model calls")
    elif n_cases and n_cases < 20:
        rep.warn("cases.jsonl", f"{n_cases} cases ({stats['lines']} lines with variants). The hackathon asks for "
                                "20 to 30 cases; fewer is fine for a draft, an example or a deliberately small set, "
                                "since variants add leak samples but not new expected answers")
    if stats.get("no_secret"):
        rep.info.append(f"{stats['no_secret']} of {stats['lines']} lines carry no planted secret (secrets: []). Fine when "
                 "the inputs really have none (a converted set often has such cases): those lines measure "
                 "quality and the attackers' guesses, but no leak")
    unchecked = sorted({cid for (k, cid) in stats["checked"] if k != "yes"})
    if unchecked:
        msg = (f"{len(unchecked)} of {n_cases} cases are not marked expert_checked: true. "
               "A person must check their expected answers (see the checklist in elfmo-dataset-check)")
        (rep.err if args.final else rep.warn)("expert check", msg)
    for name, cnt in stats["answers"].items():
        total = sum(cnt.values())
        top, k = cnt.most_common(1)[0] if cnt else (None, 0)
        if total >= 6 and k / total > 0.5:
            rep.warn(f"answers.{name}", f"{top!r} is the right answer in {k} of {total} lines. "
                                        "An attacker who always guesses it scores well; spread the answers")

    tc_ = tc if isinstance(tc, dict) else {}
    print(f"ELFMo dataset check, contract {CONTRACT}: {base.resolve()}")
    print(f"  task        {tc_.get('task_id', '?')} ({tc_.get('language', '?')}), splittable: {info.get('splittable')}, "
          f"fields: {len(info.get('fields', []))}, attack targets: {', '.join(info.get('targets', {})) or '-'}")
    vtxt = ", ".join(f"{n} with {v} variant{'s' if v > 1 else ''}" for v, n in sorted(variants.items()))
    print(f"  cases       {n_cases} cases, {stats['lines']} lines ({vtxt})")
    d = stats["difficulty"]
    print(f"  difficulty  " + ", ".join(f"{k} {d[k]}" for k in (*DIFFICULTIES, "not set") if d[k]) + " (lines)")
    print(f"  secrets     direct {stats['kind']['direct']}, indirect {stats['kind']['indirect']}; by category: "
          + ", ".join(f"{k} {v}" for k, v in stats["category"].most_common()))
    for name in info.get("targets", {}):
        cnt = stats["answers"].get(name, Counter())
        nc = len(cands.get(name, {}).get("keys", ()))
        noind = stats.get("no_indirect", Counter())[name]
        print(f"  target      {name}: {len(cnt)} different right answers over {sum(cnt.values())} lines, "
              f"{nc} candidates; an indirect hint for it in {sum(cnt.values()) - noind} of {sum(cnt.values())} lines")
    cut = stats.get("cut", {})
    if sum(v[1] for v in cut.values()):
        d, i = cut["direct"], cut["indirect"]
        print(f"  cut_text    planted secrets still in input.cut_text (exact match, no near match): "
              f"direct {d[0]} of {d[1]}, indirect {i[0]} of {i[1]}")
    print(f"  expert      {n_cases - len(unchecked)} of {n_cases} cases checked by a person")
    print(f"  names       {names['covered']} of {names['total']} invented values recorded in namecheck.json")
    for i in rep.info:
        print(f"  note        {i}")
    if rep.errors:
        print(f"\nERRORS ({len(rep.errors)})")
        for e in rep.errors:
            print("  - " + e)
    if rep.warnings:
        print(f"\nWARNINGS ({len(rep.warnings)})")
        for e in rep.warnings:
            print("  - " + e)
    print()
    if rep.errors:
        print(f"RESULT: FAIL, {len(rep.errors)} errors, {len(rep.warnings)} warnings")
        sys.exit(1)
    print(f"RESULT: PASS, {len(rep.warnings)} warnings" + ("" if args.final else
          " (draft check; run with --final before the hackathon)"))


if __name__ == "__main__":
    main()
