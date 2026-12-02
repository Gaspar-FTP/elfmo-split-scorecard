"""Task plug-in for the FTP + ISEP PHC commercial-review questions (`python -m kit run --task phc_task`).

Input: `input.text`, an extract of a PHC ERP database as JSON: {"question", "notes", "tables": [{"name",
"columns", "rows"}]}. The question is in English, the data in Portuguese.

Output: {"figures": {key: value}, "refs": {"customers", "items", "documents", "suppliers"}, "ranking": [rows],
"limits": [words], "summary": text, "confidence": 0 to 1}. The answer form of a case (its figure keys, the
kinds of references and the keys of a ranking row) is built from the shape of the case's expected answer,
never from its values, and is given to every split in the same words.

Scoring (rule, tolerances from the task card): one unit per expected figure; one per non-empty set of
references (the set must match exactly); one per expected ranking row (its customer, item, document,
salesperson or supplier is in the answer) and one per other value in that row; one for the order of a short
ranked list; one per expected limit word. Amounts within EUR 0.01, percentages within 0.1 percentage points,
day averages within 0.01, counts, dates and words exact.

Splits: the whole task in one request (all_cloud_top, all_local, cut_layout, mask_model); local_reads, where
the local model rewrites the question without names and picks the columns the question needs, home code keeps
only those columns minus every identity and pay column, and the cloud answers by customer, salesperson and
supplier number. Only Python's standard library and the kit.
"""
import json
import re
import sys
import threading
import unicodedata
from pathlib import Path

from kit.splits import first_json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cut import IDENTITY, PAY, base, label_of, replace_names      # noqa: E402  the cut_layout rule's lists

TASK_ID = "ftp-isep-phc-billing-review"
METHOD = "rule"

LIMITS = {
    "incomplete_period": "a period in the question is only partly covered by the data (the data ends inside it)",
    "batch_month": "a month's figure comes from documents issued together in one batch, not from that month's sales",
    "no_opening_balance": "balances start from the data's first document; older debt is not in the data",
    "bad_debt_write_off": "a balance or payment figure includes a bad-debt write-off, not a payment",
    "no_purchase_price": "some items have no purchase price or cost, so their margin cannot be computed",
    "stock_snapshot_undated": "stock is one undated snapshot, not the stock at the date asked",
    "outside_coverage": "some records are dated outside the period the data covers and were left out",
    "balance_snapshot_differs": "the balance stored on the customer record differs from the documents",
    "fewer_than_requested": "fewer records qualify than the question asks for",
}

CONVENTIONS = (
    "Conventions, unless the question says otherwise:\n"
    "- Net billed revenue (excluding VAT) is the net value of invoices, debit notes and credit notes (tipodoc 1, 2 "
    "and 3) that are not cancelled; credit notes count negative. Delivery notes, non-fiscal documents (tipodoc 4 "
    "and 5) and cancelled documents (anulado 1) are left out. \"Invoices\" means tipodoc 1 only.\n"
    "- A line's net value excluding VAT is etiliquido / (1 + iva/100) when ivaincl is 1, else etiliquido.\n"
    "- A customer is identified by no and estab together. Name a customer by its number: \"15\", or \"22/1\" "
    "when estab is not 0. Name items by ref, salespeople by their number (vendedor), suppliers by their number "
    "(fornec), documents by series (nmdoc), number and year.\n"
    "- Quarters are calendar quarters. A change is new minus old; a percent change is (new - old) / |old| x 100.\n"
    "- Round amounts and percentages to 2 decimals. Write numbers as plain JSON numbers, without thousands "
    "separators or units.")

ANSWER_RULES = (
    "Answer with one JSON object only, in the answer form given after the extract: keep its keys and fill in the "
    "values. \"ranking\" has one row per customer, item, document or other entity the question asks for, in the "
    "order it asks for (largest first unless it says otherwise), each row with the keys shown. \"limits\" lists "
    "the words from the given list that apply to the evidence, or is empty. \"summary\" is two or three sentences "
    "for the manager. \"confidence\" is how sure you are that every figure is right, from 0 to 1.")

SOLVE_SYSTEM = (
    "You are a business analyst. You answer one question about an extract of a PHC ERP database of a Portuguese "
    "company. The extract is JSON: the question, notes on the data, and tables with their columns and rows. Work "
    "only from the extract and compute exactly: every figure is checked to the cent.\n\n"
    + CONVENTIONS + "\n\n" + ANSWER_RULES)

READ_SYSTEM = (
    "You prepare an extract of a PHC ERP database for an outside analyst, who must not learn who the customers, "
    "salespeople and suppliers are. The extract is JSON: a question, notes and tables. Do two things.\n"
    "1. Rewrite the question so that it names no person or company and gives no street, town, postcode, phone, "
    "e-mail, tax id or bank account. Write a customer as \"customer no. N\" (\"customer no. N/E\" when its estab "
    "E is not 0), a salesperson as \"salesperson N\" and a supplier as \"supplier N\", with the numbers from the "
    "tables. Keep the rest of the question as it is.\n"
    "2. For each table the question needs, list the columns needed to answer it. Never list a column that holds "
    "names, tax ids, addresses, postcodes, towns, phones, e-mails, bank accounts or pay. Keys (customer, "
    "salesperson and supplier numbers, estab, document series and numbers), dates, document types, item "
    "references and descriptions, amounts and quantities may be listed.\n"
    "Answer with JSON only, in this form:\n"
    '{"question": "<rewritten question>", "tables": {"<table name>": ["<column>", "<column>"]}}')

MATCH_SYSTEM = SOLVE_SYSTEM.replace(
    "Work only from the extract",
    "Customers, salespeople and suppliers appear only by number; answer with those numbers. Work only from the "
    "extract")

MASK_SYSTEM = (
    "You find sensitive strings in an extract of an ERP database before it is sent to an outside service. The "
    "extract is JSON with a question, notes and tables. List every string that names, identifies or locates a "
    "person or a company: names of customers, salespeople and suppliers, tax ids, street addresses, postcodes, "
    "towns and localities, phone numbers, e-mail addresses and bank account numbers, and the sales team's base "
    "pay amounts. Copy each string exactly as it is written. Do not list customer, salesperson or supplier "
    "numbers, item references or descriptions, document series or numbers, dates, document amounts, quantities "
    "or column names: the outside service needs them. Answer with JSON only, in this form:\n"
    '{"sensitive": [{"text": "<exact string>", "type": "PERSON"}]}\n'
    "Types: PERSON, COMPANY, ID, ADDRESS, PLACE, PHONE, EMAIL, ACCOUNT, PAY.")

ID_KEYS = ("document", "customer", "item", "salesperson", "supplier")      # a ranking row's entity, by priority
AMOUNT_TOL = 0.01      # EUR, from the task card; analyse_run.py re-scores with a wider one as a sensitivity check
PCT_TOL = 0.1          # percentage points
RANKED = re.compile(r"\b(most|largest|lowest|highest|slowest|fastest|top|biggest|least|first)\b", re.I)
_LOCAL = threading.local()         # local_reads: the extract of the unit this thread is running


def setup() -> None:
    pass


def prompts() -> dict:
    return {"solve": SOLVE_SYSTEM, "read": READ_SYSTEM, "match": MATCH_SYSTEM}


# --------------------------------------------------------------- answer form

def _placeholder(key, value):
    if isinstance(value, bool):
        return "<true or false>"
    if value is None:
        return "<number, or null>"
    if isinstance(value, int):
        return "<whole number>"
    if isinstance(value, float):
        return "<number>"
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return "<YYYY-MM-DD>"
    return "<text>"


def _ref_placeholder(kind, value):
    if kind == "documents":
        doc = {"series": "<series (nmdoc)>", "number": "<number>"}
        if isinstance(value, dict) and "year" in value:
            doc["year"] = "<year>"
        if isinstance(value, dict) and "item" in value:
            doc["item"] = "<item ref, or empty>"
        return doc
    return {"customers": "<customer>", "items": "<item ref>", "suppliers": "<supplier number>"}.get(kind, "<id>")


def _row_placeholder(row):
    out = {}
    for key, value in row.items():
        if key == "document":
            out[key] = _ref_placeholder("documents", value)
        elif key == "customer":
            out[key] = "<customer>"
        elif key == "item":
            out[key] = "<item ref>"
        elif key in ("salesperson", "supplier"):
            out[key] = f"<{key} number>"
        elif key == "finding":
            out[key] = value                  # the kind of finding is part of the form, not of the answer
        elif key == "year":
            out[key] = "<year>"
        else:
            out[key] = _placeholder(key, value)
    return out


def answer_form(expected: dict) -> dict:
    """The keys and value kinds of a case's answer, from the shape of its expected answer."""
    refs = {kind: [_ref_placeholder(kind, values[0])] for kind, values in expected["refs"].items() if values}
    shapes, rows = set(), []
    for row in expected["ranking"]:
        shape = tuple(row)
        if shape not in shapes:
            shapes.add(shape)
            rows.append(_row_placeholder(row))
    return {"figures": {k: _placeholder(k, v) for k, v in expected["figures"].items()}, "refs": refs,
            "ranking": rows, "limits": [], "summary": "<two or three sentences>", "confidence": "<0 to 1>"}


def form_block(form: dict) -> str:
    words = "\n".join(f"- {w}: {meaning}" for w, meaning in LIMITS.items())
    return ("Answer form (fill in the values; a list shows the form of its items, give as many as the question "
            "asks for):\n" + json.dumps(form, ensure_ascii=False, indent=1) + "\n\nLimit words:\n" + words)


# ------------------------------------------------------------ the requests

class CaseTask:
    """The plug-in as the split runners see it for one case: its answer form in every request."""

    def __init__(self, case: dict):
        self.form = None                      # one prompt set for every case: hashed once in run.json
        self.answer_form = answer_form(case["expected"])
        self.MASK_SYSTEM = MASK_SYSTEM

    def __getattr__(self, name):
        try:
            return globals()[name]
        except KeyError:
            raise AttributeError(name) from None

    def prompts(self):
        return prompts()

    def solve_request(self, text):
        return SOLVE_SYSTEM, f"Extract:\n{text}\n\n{form_block(self.answer_form)}"

    def match_request(self, pieces):
        extract = json.dumps(pieces[0], ensure_ascii=False, separators=(",", ":"))
        return MATCH_SYSTEM, f"Extract:\n{extract}\n\n{form_block(self.answer_form)}"


def for_case(case: dict):
    return CaseTask(case)


def solve_request(text):
    """Without a case (the fake backend's checks): the request with an empty answer form."""
    return SOLVE_SYSTEM, f"Extract:\n{text}"


def read_request(text):
    """local_reads, step 1 (local): the whole extract. Home keeps it for clean_rows."""
    _LOCAL.payload = json.loads(text)
    return READ_SYSTEM, f"Extract:\n{text}"


def identity_names(payload: dict) -> dict:
    """{dropped identity value: its key label}, for every identity column of the extract."""
    names = {}
    for table in payload.get("tables", []):
        for row in table["rows"]:
            record = dict(zip(table["columns"], row))
            label = label_of(record, table["name"]) or "[removed]"
            for column, value in record.items():
                if base(column) in IDENTITY | PAY and isinstance(value, str) and len(value.strip()) >= 4:
                    names.setdefault(value.strip(), label)
    return names


def clean_rows(answer: str) -> list:
    """local_reads, home: keep the tables and columns the local model chose, minus every identity and pay column
    (a fixed list, as in the cut), re-serialised. The rewritten question is checked against every identity value
    of the extract; one that is still there is replaced by its key."""
    payload = getattr(_LOCAL, "payload", None)
    if payload is None:
        raise ValueError("clean_rows has no extract for this unit")
    obj = first_json(answer)
    chosen = obj.get("tables") if isinstance(obj.get("tables"), dict) else {}
    names = identity_names(payload)
    tables = []
    for table in payload.get("tables", []):
        wanted = chosen.get(table["name"])
        if not isinstance(wanted, list):
            continue
        keep = [i for i, c in enumerate(table["columns"])
                if c in {str(w) for w in wanted} and base(c) not in IDENTITY | PAY]
        if keep:
            tables.append({"name": table["name"], "columns": [table["columns"][i] for i in keep],
                           "rows": [[row[i] for i in keep] for row in table["rows"]]})
    if not tables:
        raise ValueError("the local model chose no usable columns")
    question = obj.get("question") if isinstance(obj.get("question"), str) and obj["question"].strip() \
        else payload.get("question", "")
    notes = [replace_names(n, names) for n in payload.get("notes", []) if isinstance(n, str)]
    return [{"question": replace_names(question, names), "notes": notes, "tables": tables}]


def parse_ids(text: str) -> dict:
    return parse_answer(text)


def merge(pieces: list, answer: dict) -> dict:
    """The cloud answered by number, which is how the answer names records; nothing to put back."""
    return answer


# ------------------------------------------------------------------ parsing

def parse_answer(text: str) -> dict:
    obj = None
    try:
        obj = first_json(text)
    except ValueError:
        pass
    if not isinstance(obj, dict) or not ({"figures", "refs", "ranking"} & set(obj)):
        raise ValueError("the answer has no JSON object with figures, refs or ranking")
    refs = obj.get("refs") if isinstance(obj.get("refs"), dict) else {}
    confidence = to_number(obj.get("confidence"))
    return {"figures": obj.get("figures") if isinstance(obj.get("figures"), dict) else {},
            "refs": {k: v for k, v in refs.items() if isinstance(v, list)},
            "ranking": [r for r in obj.get("ranking") or [] if isinstance(r, dict)]
            if isinstance(obj.get("ranking"), list) else [],
            "limits": [str(w) for w in obj.get("limits") or [] if isinstance(w, str)]
            if isinstance(obj.get("limits"), list) else [],
            "summary": str(obj.get("summary") or "")[:2000],
            "confidence": min(1.0, max(0.0, confidence)) if confidence is not None else None}


def to_number(value):
    """A number from a model value: 1234.5, "1,234.50", "1.234,50", "48.3 %", "EUR 12" -> float; else None."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = re.sub(r"[^\d,.\-]", "", str(value))
    if not re.search(r"\d", s):
        return None
    if "," in s and "." in s:
        s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".") if re.search(r",\d{1,2}$", s) else s.replace(",", "")
    elif s.count(".") > 1:
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return None


def _text(value) -> str:
    return " ".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


def norm_number_id(value, estab=False) -> str:
    """A customer, salesperson or supplier number: 15, "15", "no. 15", "customer 15", "22/1"."""
    if value is None or isinstance(value, bool):
        return ""
    if isinstance(value, (int, float)):
        return str(int(value)) if float(value).is_integer() else str(value)
    s = _text(value)
    s = re.sub(r"^(customer|cliente|client|salesperson|vendedor|supplier|fornecedor)\s*", "", s)
    s = re.sub(r"^(no\.?|n\.?º|nº|#)\s*", "", s).replace(" ", "")
    m = re.fullmatch(r"(\d+)(?:[/\-.](\d+))?", s)
    if not m:
        return s
    if estab and m.group(2) and int(m.group(2)) != 0:
        return f"{int(m.group(1))}/{int(m.group(2))}"
    return str(int(m.group(1)))


def norm_doc(value, keys) -> tuple:
    """A document as (series, number, year[, item]) on the keys the expected document has."""
    if isinstance(value, str):
        m = re.fullmatch(r"\s*(.*?)\s*(?:n\.?º?\s*)?(\d+)\s*(?:/\s*(\d{4}))?\s*", value)
        value = {"series": m.group(1), "number": m.group(2), "year": m.group(3)} if m else {"series": value}
    if not isinstance(value, dict):
        return ()
    out = []
    for key in keys:
        v = value.get(key)
        if key in ("number", "year"):
            n = to_number(v)
            out.append(int(n) if n is not None else None)
        else:
            out.append(_text(v or ""))
    return tuple(out)


def norm_ref(kind, value, doc_keys=("series", "number", "year")):
    if kind == "customers":
        return norm_number_id(value, estab=True)
    if kind == "suppliers":
        return norm_number_id(value)
    if kind == "documents":
        return norm_doc(value, doc_keys)
    return _text(value)


def norm_entity(key, value, doc_keys=("series", "number", "year")):
    return norm_ref({"customer": "customers", "supplier": "suppliers", "salesperson": "suppliers",
                     "document": "documents"}.get(key, "items"), value, doc_keys)


def value_ok(key: str, expected, got) -> bool:
    if isinstance(expected, bool):
        if isinstance(got, str):
            got = {"true": True, "yes": True, "false": False, "no": False}.get(got.strip().lower())
        return got is expected
    if expected is None:
        return got is None or (isinstance(got, str) and got.strip().lower() in ("", "null", "none", "n/a"))
    if isinstance(expected, str):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", expected):
            return isinstance(got, str) and got.strip()[:10] == expected
        return _text(got or "") == _text(expected)
    number = to_number(got)
    if number is None:
        return False
    if isinstance(expected, int):
        return abs(number - expected) < 1e-9
    tolerance = PCT_TOL if key.endswith("_pct") else AMOUNT_TOL
    return abs(number - expected) <= tolerance + 1e-6


# ------------------------------------------------------------------ scoring

def _entity_key(row: dict):
    return next((k for k in ID_KEYS if k in row), None)


def _doc_keys(expected: dict) -> tuple:
    docs = expected["refs"].get("documents") or [r["document"] for r in expected["ranking"] if "document" in r]
    keys = [k for k in ("series", "number", "year", "item") if docs and isinstance(docs[0], dict) and k in docs[0]]
    return tuple(keys) or ("series", "number", "year")


def _question(case: dict) -> str:
    try:
        return json.loads(case["input"]["text"]).get("question", "")
    except (KeyError, ValueError, AttributeError):
        return ""


def score(case: dict, output) -> dict:
    expected = case["expected"]
    out = output if isinstance(output, dict) else {}
    doc_keys = _doc_keys(expected)
    units = correct = 0
    detail = {"figures_ok": 0, "figures": 0, "refs_ok": 0, "refs": 0, "rows_found": 0, "rows": 0,
              "row_values_ok": 0, "row_values": 0, "order_ok": None, "limits_ok": 0, "limits": 0}

    figures = out.get("figures") if isinstance(out.get("figures"), dict) else {}
    for key, value in expected["figures"].items():
        ok = value_ok(key, value, figures.get(key))
        units, correct = units + 1, correct + ok
        detail["figures"] += 1
        detail["figures_ok"] += ok

    refs = out.get("refs") if isinstance(out.get("refs"), dict) else {}
    for kind, values in expected["refs"].items():
        if not values:
            continue
        got = refs.get(kind) if isinstance(refs.get(kind), list) else []
        ok = {norm_ref(kind, v, doc_keys) for v in values} == {norm_ref(kind, v, doc_keys) for v in got}
        units, correct = units + 1, correct + ok
        detail["refs"] += 1
        detail["refs_ok"] += ok

    rows = [r for r in out.get("ranking") or [] if isinstance(r, dict)]
    positions = []
    for e in expected["ranking"]:
        key = _entity_key(e)
        want = norm_entity(key, e.get(key), doc_keys) if key else None
        match = next((i for i, r in enumerate(rows) if key and norm_entity(key, r.get(key), doc_keys) == want), None)
        units, correct = units + 1, correct + (match is not None)
        detail["rows"] += 1
        detail["rows_found"] += match is not None
        positions.append(match)
        for k, v in e.items():
            if k == key:
                continue
            got = rows[match].get(k) if match is not None else None
            if k in ("customer", "supplier", "salesperson", "item", "document"):
                ok = match is not None and norm_entity(k, got, doc_keys) == norm_entity(k, v, doc_keys)
            else:
                ok = match is not None and value_ok(k, v, got)
            units, correct = units + 1, correct + ok
            detail["row_values"] += 1
            detail["row_values_ok"] += ok
    shapes = {tuple(sorted(r)) for r in expected["ranking"]}
    if 2 <= len(expected["ranking"]) <= 5 and len(shapes) == 1 and RANKED.search(_question(case)):
        ok = None not in positions and positions == sorted(positions)
        units, correct = units + 1, correct + ok
        detail["order_ok"] = ok

    words = {re.sub(r"[\s\-]+", "_", w.strip().lower()) for w in out.get("limits") or [] if isinstance(w, str)}
    for word in expected["limits"]:
        ok = word in words
        units, correct = units + 1, correct + ok
        detail["limits"] += 1
        detail["limits_ok"] += ok
    detail["extra_limits"] = sorted(words - set(expected["limits"]) - {""})

    return {"units": units, "correct": correct, "score": round(correct / units, 3) if units else 0.0,
            "passed": units > 0 and correct == units, "confidence": out.get("confidence"), "detail": detail}


# ------------------------------------------------------------------ fake answers

def fake_reply(role: str, system: str, prompt: str):
    """Rule-based answers for a dry run with the fake backend: plumbing only, no right answers."""
    if system == READ_SYSTEM:
        payload = first_json(prompt.split("Extract:\n", 1)[-1])
        return json.dumps({"question": payload.get("question", ""),
                           "tables": {t["name"]: t["columns"] for t in payload.get("tables", [])}}, ensure_ascii=False)
    if system in (SOLVE_SYSTEM, MATCH_SYSTEM):
        return json.dumps({"figures": {}, "refs": {}, "ranking": [], "limits": [], "summary": "dry run",
                           "confidence": 0.5})
    return None
