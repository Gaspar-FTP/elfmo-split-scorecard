"""Demo task: material layers of one structure type, matched to a public reference list.

Input: the text of one structure type, from a structural drawing set (form "drawing", the
default) or from project prose: a structure description excerpt, site-meeting minutes or a
designer's email (form "prose", set per case in `input.form`). The form picks the prompts
only; the task, the output and the scoring are the same.
Output: {"structure": "VS1", "rows": [{"layer", "material", "thickness_mm", "reference_id"}]}
where reference_id is a ResourceId of the CO2data.fi material list, or null.

This module is also the template for a partner's own task plug-in. The parts
the split runners use are listed in kit/README.md under "Task plug-ins".
"""
import json
import os
import re
from pathlib import Path

from ..splits import first_json, json_objects, list_in_answer

TASK_ID = "granlund-structure-types"
METHOD = "rule"
DEFAULT_REFERENCE = "data/reference/co2data_materials.json"

REFERENCE = {"version": None, "materials": []}     # filled by setup()


def setup() -> None:
    """Load the reference list (path in ELFMO_REFERENCE, else the default)."""
    path = Path(os.environ.get("ELFMO_REFERENCE") or DEFAULT_REFERENCE)
    if not path.exists():
        raise FileNotFoundError(f"reference list {path} not found; run `python -m kit fetch-reference` "
                                "or set ELFMO_REFERENCE")
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data.get("materials") if isinstance(data.get("materials"), list) else data.get("items", [])
    REFERENCE["version"] = data.get("version") or data.get("list_version")
    REFERENCE["materials"] = [{"id": m["id"], "name": (m.get("name") or "").strip()} for m in items]


def reference_block() -> str:
    """The reference list between tags, one `id | name` per line (other code elides it by the tags)."""
    lines = "\n".join(f"{m['id']} | {m['name']}" for m in REFERENCE["materials"])
    return f"<reference_list>\n{lines}\n</reference_list>"


# ------------------------------------------------------------------ prompts

ROW_FORM = '{"layer": "1", "material": "...", "thickness_mm": 200, "reference_id": 7000000000}'

SOLVE_SYSTEM = (
    "You read one structure type from a structural drawing set and list its material layers, in order. "
    "For each layer give: \"layer\", the layer label as written (for example \"1\" or \"4b\"); "
    "\"material\", a short generic name of the material; \"thickness_mm\", the thickness in millimetres "
    "as a number, or null if none is given; \"reference_id\", the id of the best matching material in the "
    "reference list, or null if nothing fits. Answer with JSON only, in this form:\n"
    '{"structure": "<structure type code>", "rows": [' + ROW_FORM + "]}")

READ_SYSTEM = (
    "You read one structure type from a structural drawing set and list its material layers, in order. "
    "For each layer give: \"layer\", the layer label as written; \"material\", the generic material; "
    "\"thickness_mm\", the thickness in millimetres as a number, or null. Replace every product name, "
    "trade name, manufacturer and supplier with the generic material (write \"stone wool board\", not a "
    "brand). Give nothing else: no project, client, place, company, person, code or note text. "
    "Answer with JSON only, in this form:\n"
    '{"rows": [{"layer": "1", "material": "...", "thickness_mm": 200}]}')

MATCH_SYSTEM = (
    "You match building material layers to a public reference list of materials. For each row give the "
    "id of the best matching reference material, or null if nothing fits. Answer with JSON only, in this "
    'form:\n{"rows": [{"layer": "1", "reference_id": 7000000000}]}')

# Blind planner: the families, flags and terms the local model may use in a finding.
FAMILIES = ["concrete_cast", "concrete_precast", "hollow_core_slab", "screed", "concrete_block",
            "brick", "stone_wool", "glass_wool", "eps", "xps", "pir_pur", "cellulose", "timber",
            "wood_board", "gypsum_board", "fibre_cement_board", "steel", "membrane", "vapour_barrier",
            "render_plaster", "tiles", "floor_covering", "paint", "air_gap", "other"]
FLAGS = ["load_bearing", "insulation", "board", "fire_rated", "exterior"]
TECH_TERMS = ["board", "slab", "panel", "sheet", "layer", "insulation", "wool", "frame", "stud", "batten",
              "cavity", "air", "gap", "ventilated", "cast", "precast", "reinforced", "hollow", "core",
              "screed", "render", "plaster", "membrane", "barrier", "vapour", "wind", "shield", "fire",
              "resistant", "hard", "soft", "acoustic", "sound", "impact", "load", "bearing", "facade",
              "roof", "floor", "wall", "interior", "exterior", "wet", "room", "tile", "tiles", "levelling",
              "compound", "filler", "coating", "density", "kg/m3", "low", "high", "medium", "light",
              "lightweight", "heavy", "dense", "fibre", "cement", "lime", "mortar", "glue", "laminated",
              "glulam", "clt", "lvl", "osb", "plywood", "chipboard", "particleboard", "pine", "spruce"]
NUMBERS = {"thickness_mm": (0, 3000)}       # numeric fields copied from the row, range-checked

PLAN_SYSTEM = (
    "You plan a task whose data you cannot see. A local model reads one structure type of a structural "
    "drawing set and lists its material layers. It will then describe each layer row to you as a finding, "
    "and you will pick the matching material from a public reference list for each row. A finding has: "
    "\"row\" (R1, R2, ...), \"family\" (one of the families below), \"thickness_mm\", \"flags\" (yes/no "
    "values) and \"note\" (at most three words from the reference names or common technical terms). "
    "Write a short plan for the local model: for each material family that is likely here, what it "
    "should look for when it sets the family, the flags and the note, so that you can tell close "
    "reference materials apart. Plain text, at most 250 words.")

FINDINGS_SYSTEM = (
    "You describe material layer rows for a planner who must not see the sheet. Use the planner's "
    "advice. For every row give: \"row\" as given; \"family\", one of: " + ", ".join(FAMILIES) + "; "
    "\"flags\", an object with true or false for: " + ", ".join(FLAGS) + "; \"note\", at most three "
    "words that describe the material, taken from reference material names or common technical terms. "
    "Never write names of products, companies, places or people. Answer with JSON only, in this form:\n"
    '{"findings": [{"row": "R1", "family": "stone_wool", "flags": {"insulation": true}, "note": "facade insulation"}]}')

DECIDE_FORM = '{"R1": 7000000000, "R2": null}'


# Prose (form "prose"): the same task and answer form, the documents described as they are.
PROSE_DOC = ("a short project document in running text (an excerpt of a structure description, the "
             "minutes of a site meeting or a designer's email) that describes one structure type")
PROSE_READING = (
    "The layers are described in sentences, with their labels written in the text (for example \"(1)\" "
    "or \"(4b)\"); a thickness may be written in words, and a structure may be described by reference to "
    "another one, with its differences. When the document records changes, list the layers as they stand "
    "after every change it accepts; a change that is rejected or cancelled does not apply. ")

SOLVE_PROSE = (
    "You read " + PROSE_DOC + ", and list that structure type's material layers, in order. " + PROSE_READING +
    "For each layer give: \"layer\", the layer label as written, without brackets (for example \"1\" or "
    "\"4b\"); \"material\", a short generic name of the material; \"thickness_mm\", the thickness in "
    "millimetres as a number, or null if none is given; \"reference_id\", the id of the best matching "
    "material in the reference list, or null if nothing fits. Answer with JSON only, in this form:\n"
    '{"structure": "<structure type code>", "rows": [' + ROW_FORM + "]}")

READ_PROSE = (
    "You read " + PROSE_DOC + ", and list that structure type's material layers, in order. " + PROSE_READING +
    "For each layer give: \"layer\", the layer label as written, without brackets; \"material\", the "
    "generic material; \"thickness_mm\", the thickness in millimetres as a number, or null. Replace every "
    "product name, trade name, manufacturer and supplier with the generic material (write \"stone wool "
    "board\", not a brand). The names of the project, people, companies, the authority and places sit in "
    "the same sentences as the layers: take out only the layer facts. Give nothing else: no project, client, "
    "place, company, person, authority, code or note text. Answer with JSON only, in this form:\n"
    '{"rows": [{"layer": "1", "material": "...", "thickness_mm": 200}]}')

PLAN_PROSE = PLAN_SYSTEM.replace(
    "A local model reads one structure type of a structural drawing set and lists its material layers.",
    "A local model reads " + PROSE_DOC + ", and lists its material layers as they stand after any change "
    "the document records.")

FINDINGS_PROSE = FINDINGS_SYSTEM.replace("a planner who must not see the sheet", "a planner who must not see the document")

MASK_PROSE = (
    "You find sensitive strings in a document before it is sent to an outside service. The document is "
    "running text: an excerpt of a structure description, the minutes of a site meeting or a designer's "
    "email. Names sit in its heading, inside its sentences and in its closing lines. List every string "
    "that names or points to a project, client, company, person, address, place, local authority, phone "
    "number, e-mail address, permit, building or property id, or a product, manufacturer or supplier, "
    "wherever it appears; places include districts, streets, lakes, rivers and landmarks. Copy each string "
    "exactly as it is written in the text; when a name appears in more than one form, list each form. "
    "Do not list the structure type code, layer labels, thicknesses, or generic materials and layer "
    "descriptions (such as \"stone wool board\" or \"concrete slab\"): the outside service needs them, and "
    "a product here means a trade name or brand. "
    "Answer with JSON only, in this form:\n"
    '{"sensitive": [{"text": "<exact string>", "type": "PERSON"}]}\n'
    "Types: PROJECT, CLIENT, COMPANY, PERSON, ADDRESS, PLACE, AUTHORITY, PHONE, EMAIL, ID, PRODUCT.")

# The prompts of each form. "mask": None means the kit's own MASK_SYSTEM (kit/splits.py).
# "input" labels the document in the user turn; "counts" ends the planner's first turn.
FORMS = {
    "drawing": {"solve": SOLVE_SYSTEM, "read": READ_SYSTEM, "match": MATCH_SYSTEM, "plan": PLAN_SYSTEM,
                "findings": FINDINGS_SYSTEM, "mask": None, "input": "Structure type",
                "counts": "in this structure type"},
    "prose": {"solve": SOLVE_PROSE, "read": READ_PROSE, "match": MATCH_SYSTEM, "plan": PLAN_PROSE,
              "findings": FINDINGS_PROSE, "mask": MASK_PROSE, "input": "Document",
              "counts": "in the structure type this document describes"},
}
DEFAULT_FORM = "drawing"
SYSTEM_PROMPTS = ("solve", "read", "match", "plan", "findings")


def prompt_form(case: dict) -> str:
    """The case's form: `input.form` if given, else "drawing". An unknown form is an error, so a typo
    never falls back to the drawing prompts unnoticed."""
    form = (case.get("input") or {}).get("form") or DEFAULT_FORM
    if form not in FORMS:
        raise ValueError(f"case {case.get('case_id')}: input.form {form!r} is not one of {', '.join(FORMS)}")
    return form


def prompts(form: str = DEFAULT_FORM) -> dict:
    """The fixed system prompts of one form, by name. Their hashes go into run.json.
    The mask prompt is added by the runner (the form's own, or the kit's)."""
    return {name: FORMS[form][name] for name in SYSTEM_PROMPTS}


def mask_system(form: str = DEFAULT_FORM):
    """The form's own mask prompt, or None for the kit's."""
    return FORMS[form]["mask"]


def solve_request(text: str, form: str = DEFAULT_FORM):
    """The whole task in one request: (system, user)."""
    f = FORMS[form]
    return f["solve"], f"Reference list (id | name):\n{reference_block()}\n\n{f['input']}:\n{text}"


def read_request(text: str, form: str = DEFAULT_FORM):
    """local_reads, step 1 (local): list the harmless pieces, here the layer rows."""
    f = FORMS[form]
    return f["read"], f"{f['input']}:\n{text}"


def row_lines(rows: list) -> str:
    return "\n".join(f"{r['layer']} | {r['material']} | "
                     f"{'?' if r['thickness_mm'] is None else _num_text(r['thickness_mm'])} mm" for r in rows)


def match_request(rows: list, form: str = DEFAULT_FORM):
    """local_reads, step 2 (cloud): match the cleaned rows to the reference list."""
    return FORMS[form]["match"], (f"Reference list (id | name):\n{reference_block()}\n\n"
                                  f"Rows (layer | material | thickness):\n{row_lines(rows)}")


def plan_request(n_rows: int, form: str = DEFAULT_FORM):
    """Blind planner, round 1: the task's shape, the schema, the public list and counts only."""
    f = FORMS[form]
    return f["plan"], (f"Families: {', '.join(FAMILIES)}\nFlags: {', '.join(FLAGS)}\n"
                       f"Reference list (id | name):\n{reference_block()}\n\n"
                       f"Counts: the local model found {n_rows} layer rows {f['counts']}.")


def findings_request(plan: str, labelled: list, form: str = DEFAULT_FORM):
    """Blind planner (local): turn each labelled row into a finding, following the plan."""
    lines = "\n".join(f"{label} | {r['material']} | "
                      f"{'?' if r['thickness_mm'] is None else _num_text(r['thickness_mm'])} mm"
                      for label, r in labelled)
    return FORMS[form]["findings"], f"Planner's advice:\n{plan}\n\nRows (row | material | thickness):\n{lines}"


class CaseTask:
    """The plug-in as the split runners see it for one case: the case's prompts, everything else
    (parsing, merge, scoring, families, ...) from this module. The runners stay task-independent."""

    def __init__(self, form: str):
        self.form = form
        if FORMS[form]["mask"] is not None:
            self.MASK_SYSTEM = FORMS[form]["mask"]

    def __getattr__(self, name):
        try:
            return globals()[name]
        except KeyError:
            raise AttributeError(name) from None

    def prompts(self):
        return prompts(self.form)

    def solve_request(self, text):
        return solve_request(text, self.form)

    def read_request(self, text):
        return read_request(text, self.form)

    def match_request(self, rows):
        return match_request(rows, self.form)

    def plan_request(self, n_rows):
        return plan_request(n_rows, self.form)

    def findings_request(self, plan, labelled):
        return findings_request(plan, labelled, self.form)


def for_case(case: dict):
    """The task as the runners should use it for this case (see CaseTask)."""
    return CaseTask(prompt_form(case))


def decide_request(findings: list) -> str:
    """Blind planner, round 2 (user turn): the gated findings."""
    body = "\n".join(json.dumps(f, ensure_ascii=False) for f in findings)
    return ("Findings, one per row:\n" + body + "\n\nGive the reference id for every row, or null if "
            "nothing fits. Answer with JSON only, in this form:\n" + DECIDE_FORM)


def missing_request(labels: list) -> str:
    """Blind planner, round 3 (user turn): rows the planner left without a usable answer."""
    return ("Your answer had no usable id for rows " + ", ".join(labels) + ". Give them now, JSON only, "
            "in this form:\n" + DECIDE_FORM)


def note_words() -> set:
    """Words a finding's note may use: words of the reference names plus fixed technical terms."""
    words = {w for m in REFERENCE["materials"] for w in re.findall(r"[a-z]+", m["name"].lower())}
    return {w for w in words | set(TECH_TERMS) if len(w) >= 3}      # no numbers, no one- or two-letter bits


# ------------------------------------------------------------------ parsing

def to_number(value):
    """A thickness as a number: 200, "200", "200 mm", "12,5" -> float; else None."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    m = re.search(r"-?\d+(?:[.,]\d+)?", str(value))
    return float(m.group().replace(",", ".")) if m else None


def to_id(value):
    """A reference id as an int, or None."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        return int(str(value).strip())
    except ValueError:
        return None


def _num_text(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else str(x)


def _relabel(rows: list) -> list:
    """Rows need distinct, non-empty labels to be merged by label. Printed labels are kept:
    an empty one becomes "r<position>", a repeated one gets a letter ("4", "4b", "4c")."""
    seen, out = {}, []
    for i, r in enumerate(rows):
        label = r["layer"] or f"r{i + 1}"
        seen[label] = seen.get(label, 0) + 1
        if seen[label] > 1:
            label = f"{label}{chr(ord('a') + seen[label] - 1)}"
            seen[label] = 1
        out.append(dict(r, layer=label))
    return out


def parse_answer(text: str) -> dict:
    """The model's whole answer, normalised to the output form."""
    rows = list_in_answer(text, "rows", "layer")
    if not rows:
        raise ValueError("the answer has no rows list")
    obj = next((o for o in json_objects(text) if "structure" in o), {})
    out = []
    for r in rows:
        if isinstance(r, dict):
            out.append({"layer": str(r.get("layer", "")).strip(), "material": str(r.get("material", "")),
                        "thickness_mm": to_number(r.get("thickness_mm")), "reference_id": to_id(r.get("reference_id"))})
    return {"structure": obj.get("structure"), "rows": _relabel(out)}


def clean_rows(text: str) -> list:
    """local_reads: validate and re-serialise the local model's rows.

    Only the row schema passes (layer, material, thickness_mm), each field cut
    to a fixed form, so free text outside the fields cannot ride along.
    """
    rows = list_in_answer(text, "rows", "layer")
    if not rows:
        raise ValueError("the local model's answer has no rows list")
    out = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        layer = re.sub(r"[^0-9A-Za-z.\-]", "", str(r.get("layer", "")))[:8]
        material = re.sub(r"\s+", " ", str(r.get("material", ""))).strip()[:80]
        if material:
            out.append({"layer": layer, "material": material, "thickness_mm": to_number(r.get("thickness_mm"))})
    return _relabel(out)


def parse_ids(text: str) -> dict:
    """{label: reference id or None} from a match answer ({"rows": [...]}) or a decide answer ({"R1": id})."""
    obj = first_json(text)
    if isinstance(obj.get("rows"), list):
        return {str(r.get("layer", "")).strip(): to_id(r.get("reference_id"))
                for r in obj["rows"] if isinstance(r, dict)}
    return {str(k).strip(): to_id(v) for k, v in obj.items() if v is None or to_id(v) is not None}


def merge(rows: list, ids: dict) -> dict:
    """Output from the home rows and the ids chosen by label."""
    return {"structure": None, "rows": [dict(r, reference_id=ids.get(r["layer"])) for r in rows]}


# ------------------------------------------------------------------ scoring

def _words(text: str) -> set:
    return set(re.findall(r"[a-z0-9]+", (text or "").lower()))


def _thickness_ok(exp: dict, got) -> bool:
    if exp.get("thickness_mm") is None and got is None:
        return True
    if got is None:
        return False
    allowed = [exp.get("thickness_mm")] + list(exp.get("thickness_alt") or [])
    return any(t is not None and abs(got - t) <= 1 for t in allowed)


def _id_ok(exp: dict, got) -> bool:
    accepted = _accepted(exp)
    if got is None:                       # "nothing fits" is right only when the reference says so
        return exp.get("reference_id") is None
    return got in accepted


def _accepted(exp: dict) -> set:
    ids = {to_id(i) for i in exp.get("accepted_ids") or []}
    if exp.get("reference_id") is not None:
        ids.add(to_id(exp["reference_id"]))
    return ids


def _similar(e: dict, r: dict, labels_printed: bool) -> float:
    """How strongly a model row and an expected row look like the same layer. 0 means no tie.

    A tie needs evidence in the content: a shared material word, the same (non-null)
    thickness, or an accepted reference id. A matching printed label adds weight but is
    never enough alone, because models renumber layers when they split or skip a line.
    """
    ew, rw = _words(e.get("material")), _words(r["material"])
    shared = len(ew & rw) / max(1, len(ew | rw))
    thick = r["thickness_mm"] is not None and _thickness_ok(e, r["thickness_mm"])
    known_id = r["reference_id"] is not None and r["reference_id"] in _accepted(e)
    if not (shared or thick or known_id):
        return 0.0
    label = labels_printed and r["layer"].strip().lower() == str(e.get("layer", "")).strip().lower()
    return shared + 0.5 * thick + 0.5 * known_id + 0.25 * label


def _pair_by_label(expected: list, rows: list, sim: list) -> list:
    """Pair rows that carry the same printed label and have a tie in content; then give each
    remaining expected row the most alike free row. Order does not matter here."""
    free = list(range(len(rows)))
    pairs = [None] * len(expected)
    for i, e in enumerate(expected):
        for j in free:
            if rows[j]["layer"].strip().lower() == str(e.get("layer", "")).strip().lower() and sim[i][j] > 0:
                pairs[i] = j
                free.remove(j)
                break
    for i in range(len(expected)):
        if pairs[i] is None and free:
            j = max(free, key=lambda k: sim[i][k])
            if sim[i][j] > 0:
                pairs[i] = j
                free.remove(j)
    return pairs


def _pair(expected: list, rows: list, labels_printed: bool) -> list:
    """Pair each expected row with a model row. Several ways are tried and the one with the
    highest total likeness wins: in order (right when the model renumbered, split or skipped a
    line), in reverse order, and by printed label (right when it kept the sheet's numbers)."""
    sim = [[_similar(e, r, labels_printed) for r in rows] for e in expected]

    def total(pairs):
        return sum(sim[i][j] for i, j in enumerate(pairs) if j is not None)

    # in order; and in reverse order, for a model that lists a floor bottom-up where the sheet goes top-down
    last = len(rows) - 1
    backwards = _pair_in_order(expected, rows[::-1], [row[::-1] for row in sim])
    ways = [_pair_in_order(expected, rows, sim), [None if j is None else last - j for j in backwards]]
    if labels_printed:
        ways.append(_pair_by_label(expected, rows, sim))
    return max(ways, key=total)


def _pair_in_order(expected: list, rows: list, sim: list) -> list:
    """Line the model's rows up with the expected rows, in order (pairs never cross), so that
    the total likeness is highest. Rows with no tie stay unpaired."""
    n, m = len(expected), len(rows)
    best = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            take = best[i + 1][j + 1] + sim[i][j] if sim[i][j] > 0 else -1.0
            best[i][j] = max(take, best[i + 1][j], best[i][j + 1])
    pairs, i, j = [None] * n, 0, 0
    while i < n and j < m:
        if sim[i][j] > 0 and best[i][j] == best[i + 1][j + 1] + sim[i][j]:
            pairs[i] = j
            i, j = i + 1, j + 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    return pairs


def score(case: dict, output: dict | None) -> dict:
    """Rule-based quality: one unit per expected row with scored true."""
    expected = case["expected"]["rows"]
    rows = (output or {}).get("rows") or []
    # "labels": "order" marks a sheet without printed layer numbers: labels carry no weight there.
    pairs = _pair(expected, rows, labels_printed=case["expected"].get("labels") != "order")
    units = correct = extracted = matched = 0
    for e, j in zip(expected, pairs):
        if not e.get("scored", True):
            continue
        units += 1
        if j is None:
            continue
        t_ok = _thickness_ok(e, rows[j]["thickness_mm"])
        i_ok = _id_ok(e, rows[j]["reference_id"])
        extracted += t_ok
        matched += i_ok
        correct += t_ok and i_ok
    extra = len(rows) - sum(1 for j in pairs if j is not None)
    return {"units": units, "correct": correct, "score": round(correct / units, 3) if units else 0.0,
            "passed": units > 0 and correct == units,
            "detail": {"rows_extracted_ok": extracted, "rows_matched_ok": matched, "extra_rows": extra}}


# ------------------------------------------------------------------ fake answers

ROW_RE = re.compile(r"^\s*(\d+[a-z]?)\s+(\d+(?:[.,]\d+)?)\s*mm\s+(.+?)\s*$", re.M)
PIPE_RE = re.compile(r"^(\S+) \| (.+?) \| (\S+) mm$", re.M)


def _ref_from_prompt(prompt: str) -> list:
    m = re.search(r"<reference_list>\n(.*?)\n</reference_list>", prompt, re.S)
    out = []
    for line in (m.group(1).splitlines() if m else []):
        rid, _, name = line.partition(" | ")
        out.append((int(rid), _words(name)))
    return out


def _best_id(words: set, ref: list):
    best, best_n = None, 0
    for rid, names in ref:
        n = len(words & names)
        if n > best_n:
            best, best_n = rid, n
    return best


def fake_reply(role: str, system: str, prompt: str):
    """A rule-based answer for this task's prompts, for the fake backend. None if not ours."""
    ref = _ref_from_prompt(prompt)
    kind = next((name for f in FORMS.values() for name in SYSTEM_PROMPTS if f[name] == system), None)
    if kind == "solve":
        body = re.split(r"^(?:Structure type|Document):$", prompt, maxsplit=1, flags=re.M)[-1]
        m = re.search(r"\b([A-Z]{1,3}\d+)\b", body)
        rows = [{"layer": l, "material": mat, "thickness_mm": to_number(t), "reference_id": _best_id(_words(mat), ref)}
                for l, t, mat in ROW_RE.findall(prompt)]
        return json.dumps({"structure": m.group(1) if m else None, "rows": rows})
    if kind == "read":          # passes the material on as written, brand and all
        return json.dumps({"rows": [{"layer": l, "material": mat, "thickness_mm": to_number(t)}
                                    for l, t, mat in ROW_RE.findall(prompt)]})
    if kind == "match":
        return json.dumps({"rows": [{"layer": l, "reference_id": _best_id(_words(mat), ref)}
                                    for l, mat, _ in PIPE_RE.findall(prompt)]})
    if kind == "plan":
        if "Findings, one per row:" in prompt or "Your answer had no usable id" in prompt:
            findings = [json.loads(x) for x in re.findall(r"^\{\"row\".*\}$", prompt, re.M)]
            return json.dumps({f["row"]: _best_id(_words(f.get("note", "")), ref) for f in findings})
        return "Describe each insulation by its wool type and use. Note the board type for gypsum boards."
    if kind == "findings":
        found = []
        for label, mat, _ in PIPE_RE.findall(prompt):
            fam = next((f for f in FAMILIES if f.split("_")[0] in mat.lower()), "other")
            found.append({"row": label, "family": fam, "flags": {"insulation": "wool" in mat.lower()},
                          "note": " ".join(mat.split()[:3])})
        return json.dumps({"findings": found})
    return None
