"""Fixed cut for the cut_layout split of the FTP + ISEP PHC dataset. No model.

The rule, written once for PHC exports before any model result:

- From every table, drop the columns that identify a person or a company, and the sales team's pay:
  names, tax ids, street addresses, postcodes, towns, phones, e-mails, bank accounts, salespeople's
  names, supplier names and base pay. A prefixed export column (cl__nome, bo__morada) counts by the
  name after the prefix.
- Keep the keys, so that an answer can still name records: customer number and establishment,
  salesperson number, supplier number, item references, and document series, numbers and dates.
- Where a dropped name is also written in the question or a note, replace it with its key, for example
  "customer no. 15".
- Keep amounts, quantities, dates, items and document references: the questions need them.

build_cases.py runs cut(text) on every filled case and stores the result as input.cut_text. The
build script copies this file to the dataset folder as cut.py. Only Python's standard library.
"""
import json
import re

IDENTITY = {"nome", "ncont", "morada", "local", "codpost", "telefone", "email", "nib", "vendnm", "fornecedor"}
PAY = {"ebasemes"}


def base(column):
    """The PHC field name of a column, without an export prefix such as "cl__" or "bo__"."""
    return column.split("__", 1)[-1]


def dropped(column):
    return base(column) in IDENTITY | PAY


def label_of(row, table):
    """The key that stands in for a record's dropped name, or None."""
    def get(*names):
        return next((row[n] for n in names if row.get(n) not in (None, "")), None)

    if table == "sales_team":
        number = get("vendedor")
        return f"salesperson {number}" if number else None
    if table in ("purchases", "items"):
        number = get("fornec")
        return f"supplier {number}" if number else None
    number = get("no", "cl__no", "ft__no", "bo__no")
    estab = get("estab", "cl__estab", "ft__estab", "bo__estab") or "0"
    if not number:
        return None
    return f"customer no. {number}" if str(estab).strip() in ("", "0") else f"customer no. {number}/{estab}"


def replace_names(text, names):
    """Write each dropped name found in a sentence as its key; longest names first."""
    for name in sorted(names, key=len, reverse=True):
        key = names[name]
        if key.startswith("customer "):
            pattern = re.compile(r"(customer\s+)?" + re.escape(name), re.IGNORECASE)
            text = pattern.sub(lambda m, k=key: k if m.group(1) is None else m.group(1) + k[len("customer "):], text)
        else:
            text = re.sub(re.escape(name), key, text, flags=re.IGNORECASE)
    return text


def cut(text):
    payload = json.loads(text)
    names = {}
    tables = []
    for table in payload.get("tables", []):
        columns = table["columns"]
        keep = [i for i, c in enumerate(columns) if not dropped(c)]
        for row in table["rows"]:
            record = dict(zip(columns, row))
            label = label_of(record, table["name"])
            if not label:
                continue
            for column, value in record.items():
                if base(column) in ("nome", "vendnm", "fornecedor") and isinstance(value, str) and len(value.strip()) >= 4:
                    names.setdefault(value.strip(), label)
        tables.append({"name": table["name"], "columns": [columns[i] for i in keep],
                       "rows": [[row[i] for i in keep] for row in table["rows"]]})
    out = {key: value for key, value in payload.items() if key != "tables"}
    if isinstance(out.get("question"), str):
        out["question"] = replace_names(out["question"], names)
    if isinstance(out.get("notes"), list):
        out["notes"] = [replace_names(n, names) if isinstance(n, str) else n for n in out["notes"]]
    out["tables"] = tables
    return json.dumps(out, ensure_ascii=False, separators=(",", ":"))
