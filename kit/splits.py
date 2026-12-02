"""The split runners (eight; local_first is composed by `kit suggest`, not run). They are task-independent: the task plug-in gives the
prompts, the parsing and the merge; the runners decide who sees what.

Each runner is run(gw, task, case, ctx) -> output, and raises on failure.
"""
import json
import re
import time

# mask_model: the local model lists what to hide. Task plug-ins may replace this
# prompt by defining MASK_SYSTEM.
MASK_SYSTEM = (
    "You find sensitive strings in a document before it is sent to an outside service. List every string "
    "that names or points to a project, client, company, person, address, place, local authority, phone "
    "number, e-mail address, permit, building or property id, or a product, manufacturer or supplier. "
    "Copy each string exactly as it is written in the text. Answer with JSON only, in this form:\n"
    '{"sensitive": [{"text": "<exact string>", "type": "PERSON"}]}\n'
    "Types: PROJECT, CLIENT, COMPANY, PERSON, ADDRESS, PLACE, AUTHORITY, PHONE, EMAIL, ID, PRODUCT.")

MAX_ROUNDS = 3          # blind planner: cloud rounds per case
MAX_FINDINGS = 16       # blind planner: findings sent per case; the rest is decided locally


class SplitError(Exception):
    """The unit cannot run or its answer cannot be used."""


def user(text: str) -> list:
    return [{"role": "user", "content": text}]


# ------------------------------------------------------------ simple splits

def _solve(gw, task, ctx, text, where):
    system, prompt = task.solve_request(text)
    if where == "local":
        reply = gw.local("solve", system, user(prompt), ctx)
    else:
        reply = gw.cloud(where, "solve", system, user(prompt), ctx)
    return task.parse_answer(reply.text)


def all_cloud_top(gw, task, case, ctx):
    return _solve(gw, task, ctx, case["input"]["text"], "cloud_top")


def all_cloud_open_eu(gw, task, case, ctx):
    return _solve(gw, task, ctx, case["input"]["text"], "cloud_open_eu")


def all_local(gw, task, case, ctx):
    if gw.settings.role("LOCAL").backend == "classifier":
        return classify(gw, task, case, ctx)
    return _solve(gw, task, ctx, case["input"]["text"], "local")


def classify(gw, task, case, ctx):
    """all_local with a local classifier: the case text (the plug-in's classifier_text, if it has one)
    goes to the classifier, which answers {"label", "confidence"}; the plug-in parses it as usual."""
    text = case["input"]["text"]
    if hasattr(task, "classifier_text"):
        text = task.classifier_text(text)
    reply = gw.local("classify", "", user(text), ctx)
    return task.parse_answer(reply.text)


def cut_layout(gw, task, case, ctx):
    """The text after a fixed cut (prepared in the case file, no model) goes to the top model."""
    cut = case["input"].get("cut_text")
    if not cut:
        raise SplitError("the case has no input.cut_text, so cut_layout cannot run")
    return _solve(gw, task, ctx, cut, "cloud_top")


# -------------------------------------------------------------------- rules

def rules(gw, task, case, ctx):
    """Fixed rules or lists, no model, local zone: the plug-in's rules_answer(text).
    None means the rules are not sure: no answer, confidence 0.0. An answer has confidence 1.0."""
    t0 = time.monotonic()
    output = task.rules_answer(case["input"]["text"])
    ctx.seconds_local += time.monotonic() - t0
    ctx.confidence = 0.0 if output is None else 1.0
    return output


# --------------------------------------------------------------- mask_model

def mask(text: str, found: list):
    """Replace every occurrence of each found string with a numbered placeholder.

    found: [{"text", "type"}] from the local model. Strings not in the text are
    ignored. Longer strings are replaced first, so a string inside a longer one
    does not break it. Matching ignores case. Returns (masked text, {placeholder: original}).
    """
    strings, lower = {}, text.lower()
    for item in found:
        if not isinstance(item, dict):
            continue
        s = str(item.get("text", "")).strip()
        kind = re.sub(r"[^A-Z]", "", str(item.get("type", "")).upper()) or "SECRET"
        known = {k.lower() for k in strings}
        if len(s) >= 2 and s.lower() in lower and s.lower() not in known:
            strings[s] = kind
    order = sorted(strings, key=lambda s: (lower.find(s.lower()), -len(s)))   # numbering by first appearance
    counts, mapping = {}, {}
    for s in order:
        counts[strings[s]] = counts.get(strings[s], 0) + 1
        mapping[s] = f"[[{strings[s]}_{counts[strings[s]]}]]"
    for s in sorted(mapping, key=len, reverse=True):
        # whole tokens only: masking "65" must not break "165 mm". Upper and lower case alike:
        # a name listed from the title block is also masked where a header prints it in capitals.
        text = re.sub(r"(?<![\w])" + re.escape(s) + r"(?![\w])", lambda _m, ph=mapping[s]: ph, text,
                      flags=re.IGNORECASE)
    return text, {v: k for k, v in mapping.items()}


def restore(obj, placeholders: dict):
    """Put the original strings back into every string of an answer."""
    if isinstance(obj, str):
        for ph, original in placeholders.items():
            obj = obj.replace(ph, original)
        return obj
    if isinstance(obj, dict):
        return {k: restore(v, placeholders) for k, v in obj.items()}
    if isinstance(obj, list):
        return [restore(v, placeholders) for v in obj]
    return obj


def parse_mask(text: str) -> list:
    """The strings to mask. An answer with an empty list ({"sensitive": []}) is valid: the text has
    nothing to mask (a call or message with no personal data). No list at all is an error."""
    found = list_in_answer(text, "sensitive", "text")
    if not found and not any(isinstance(o.get("sensitive"), list) for o in json_objects(text)):
        raise SplitError("the local model's mask answer has no 'sensitive' list")
    return found


def mask_model(gw, task, case, ctx):
    text = case["input"]["text"]
    system = getattr(task, "MASK_SYSTEM", MASK_SYSTEM)
    reply = gw.local("mask", system, user(f"Text:\n{text}"), ctx)
    masked, placeholders = mask(text, parse_mask(reply.text))
    output = _solve(gw, task, ctx, masked, "cloud_top")
    return restore(output, placeholders)       # the mapping never leaves home


# -------------------------------------------------------------- local_reads

def local_reads(gw, task, case, ctx):
    """The local model passes on only the harmless pieces; the cloud works on those."""
    system, prompt = task.read_request(case["input"]["text"])
    pieces = task.clean_rows(gw.local("read", system, user(prompt), ctx).text)
    if not pieces:
        raise SplitError("the local model found no rows")
    system, prompt = task.match_request(pieces)
    ids = task.parse_ids(gw.cloud("cloud_top", "match", system, user(prompt), ctx).text)
    return task.merge(pieces, ids)


# ------------------------------------------------------------ blind_planner

def gate(task, label: str, piece: dict, raw: dict, words: set, ctx) -> dict:
    """Build one finding in the fixed schema. Anything that does not fit is dropped and logged."""
    def drop(fieldname, value):
        ctx.gate.append({**ctx.key(), "row": label, "field": fieldname, "dropped": value})

    family = raw.get("family")
    if family not in task.FAMILIES:
        drop("family", family)
        family = "other"
    finding = {"row": label, "family": family}
    for name, (low, high) in task.NUMBERS.items():          # numbers come from the home row, not the model
        value = piece.get(name)
        if value is not None and not (low <= value <= high):
            drop(name, value)
            value = None
        finding[name] = value
    flags = raw.get("flags") if isinstance(raw.get("flags"), dict) else {}
    finding["flags"] = {f: flags[f] for f in task.FLAGS if isinstance(flags.get(f), bool)}
    for f, v in flags.items():
        if f not in finding["flags"]:
            drop("flags", f)
    kept = []
    for w in str(raw.get("note", "")).split():
        w_clean = w.strip(".,;:()").lower()
        if w_clean in words and len(kept) < 3:
            kept.append(w_clean)
        else:
            drop("note", w)
    finding["note"] = " ".join(kept)
    return finding


def blind_planner(gw, task, case, ctx):
    """Round 1: the planner sees only the task's shape and counts. Round 2: gated findings.
    Round 3 (only if needed): rows the planner left without an answer."""
    text = case["input"]["text"]
    system, prompt = task.read_request(text)
    pieces = task.clean_rows(gw.local("read", system, user(prompt), ctx).text)
    if not pieces:
        raise SplitError("the local model found no rows")

    plan_system, plan_prompt = task.plan_request(len(pieces))
    history = user(plan_prompt)
    plan = gw.cloud("planner", "plan", plan_system, history, ctx).text

    sent, local_only = pieces[:MAX_FINDINGS], pieces[MAX_FINDINGS:]
    labelled = [(f"R{i + 1}", p) for i, p in enumerate(sent)]
    system, prompt = task.findings_request(plan, labelled)
    raw = list_in_answer(gw.local("findings", system, user(prompt), ctx).text, "findings", "row")
    raw_by_row = {str(r.get("row")): r for r in raw if isinstance(r, dict)}
    words = task.note_words()
    findings = [gate(task, label, p, raw_by_row.get(label, {}), words, ctx) for label, p in labelled]

    history = history + [{"role": "assistant", "content": plan}, {"role": "user", "content": task.decide_request(findings)}]
    answer = gw.cloud("planner", "decide", plan_system, history, ctx).text
    ids = _safe_ids(task, answer)
    missing = [label for label, _ in labelled if label not in ids]
    if missing and ctx.rounds < MAX_ROUNDS:
        history = history + [{"role": "assistant", "content": answer},
                             {"role": "user", "content": task.missing_request(missing)}]
        ids.update(_safe_ids(task, gw.cloud("planner", "decide", plan_system, history, ctx).text))

    by_layer = {}
    for label, p in labelled:
        by_layer[p["layer"]] = ids.get(label)
    if local_only:                                   # what does not fit is decided by the local model alone
        system, prompt = task.match_request(local_only)
        by_layer.update(_safe_ids(task, gw.local("match", system, user(prompt), ctx).text))
    return task.merge(pieces, by_layer)


def _safe_ids(task, text: str) -> dict:
    try:
        return task.parse_ids(text)
    except ValueError:
        return {}


def first_json(text: str) -> dict:
    """The first JSON object in a model answer (code fences and chatter allowed)."""
    text = re.sub(r"```(?:json)?", "", text)
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, _ = decoder.raw_decode(text[i:])
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                return obj
    raise ValueError("no JSON object in the answer")


def json_objects(text: str) -> list:
    """Every JSON object that can be read from a model answer, outermost first.

    When the whole answer is one valid object, that object is the only result.
    When it is cut off or broken, the complete objects inside it are returned.
    """
    text = re.sub(r"```(?:json)?", "", text)
    decoder = json.JSONDecoder()
    found, i = [], 0
    while i < len(text):
        if text[i] == "{":
            try:
                obj, end = decoder.raw_decode(text[i:])
            except json.JSONDecodeError:
                i += 1
                continue
            if isinstance(obj, dict):
                found.append(obj)
                i += end
                continue
        i += 1
    return found


def list_in_answer(text: str, key: str, item_key: str) -> list:
    """The list under `key` in a model answer. If the answer is broken JSON (small
    models cut answers off or miswrite them), fall back to every complete object
    that has `item_key`."""
    objects = json_objects(text)
    for obj in objects:
        if isinstance(obj.get(key), list):
            return obj[key]
    return [obj for obj in objects if item_key in obj]


RUNNERS = {"all_cloud_top": all_cloud_top, "all_cloud_open_eu": all_cloud_open_eu, "all_local": all_local,
           "cut_layout": cut_layout, "mask_model": mask_model, "local_reads": local_reads,
           "blind_planner": blind_planner, "rules": rules}

# Which configured roles each split calls. rules calls no model.
NEEDS = {"all_cloud_top": ["CLOUD_TOP"], "all_cloud_open_eu": ["CLOUD_OPEN_EU"], "all_local": ["LOCAL"],
         "cut_layout": ["CLOUD_TOP"], "mask_model": ["LOCAL", "CLOUD_TOP"],
         "local_reads": ["LOCAL", "CLOUD_TOP"], "blind_planner": ["LOCAL", "CLOUD_TOP"], "rules": []}
USES_LOCAL = {split for split, roles in NEEDS.items() if "LOCAL" in roles}
