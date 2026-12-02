"""Build a synthetic customer current account (CC) for the PHC demo exports.

The supplied exports include no CC table. This script derives one from the
billing and receipt exports and adds a random opening balance per customer:

- One row per credit-sale document: FT classes 1-3, not cancelled, for a named
  customer. Point-of-sale series (ft.site set) and invoice-receipts are paid at
  issue and get no row.
- edeb (or ecred for a credit note) is the document's gross total. edebf or
  ecredf is the part settled by receipt lines (rl.ccstamp = ft.ftstamp) dated
  up to the cut-off date. Later receipts go to erec_after_cutoff.
- One opening balance per named customer, dated the day before the first
  document, drawn from a fixed seed: zero for about a third, otherwise between
  EUR 50 and 3,000. It stays open.

Only Python's standard library is required. Source rows are never printed.
"""

import argparse
import csv
import hashlib
import json
import random
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

PHC = Path(__file__).resolve().parents[1]
BILLING = PHC / "local" / "data" / "billing" / "billing_with_headers.csv"
RECEIPTS = PHC / "local" / "data" / "receipts" / "receipts_with_headers.csv"
OUTPUT = PHC / "local" / "data" / "current_account" / "cc_synthetic.csv"
GENERIC_CUSTOMER = "2"
CENT = Decimal("0.01")
COLUMNS = [
    "ccstamp", "no", "estab", "nome", "origem", "cmdesc", "nmdoc", "nrdoc",
    "datalc", "dataven", "edeb", "ecred", "edebf", "ecredf", "erec_after_cutoff",
    "ultrec", "synthetic",
]
CMDESC = {"1": "N/Fatura", "2": "N/Nt. Débito", "3": "N/Nt. Crédito"}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return [
            {key: value.strip() for key, value in row.items()}
            for row in csv.DictReader(source, delimiter=";")
        ]


def amount(value):
    try:
        return Decimal(value)
    except InvalidOperation:
        return Decimal(0)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paid_at_issue(header):
    return bool(header["ft__site"]) or "recibo" in header["ft__nmdoc"].lower()


def build(billing, receipts, cutoff, seed):
    # One row per document; the export's customer join duplicates some lines.
    documents = {}
    for row in billing:
        if row["ft__estab"] == row["cl__estab"]:
            documents.setdefault(row["ft__ftstamp"], row)
    settled = defaultdict(Decimal)
    after = defaultdict(Decimal)
    last = {}
    for line in receipts:
        received = amount(line["rl__erec"])
        when = line["re__rdata"][:10]
        if when <= cutoff:
            settled[line["rl__ccstamp"]] += received
            last[line["rl__ccstamp"]] = max(last.get(line["rl__ccstamp"], ""), when)
        else:
            after[line["rl__ccstamp"]] += received

    rows, customers = [], {}
    for stamp, head in sorted(documents.items(), key=lambda item: (item[1]["ft__fdata"], item[0])):
        no = head["ft__no"]
        if (
            head["ft__tipodoc"] not in CMDESC
            or head["ft__anulado"] != "0"
            or no == GENERIC_CUSTOMER
            or paid_at_issue(head)
        ):
            continue
        customers.setdefault((no, head["ft__estab"]), head["ft__nome"])
        total = amount(head["ft__etotal"])
        done = settled.get(stamp, Decimal(0))
        rows.append({
            "ccstamp": stamp, "no": no, "estab": head["ft__estab"], "nome": head["ft__nome"],
            "origem": "FT", "cmdesc": CMDESC[head["ft__tipodoc"]], "nmdoc": head["ft__nmdoc"],
            "nrdoc": head["ft__fno"], "datalc": head["ft__fdata"][:10], "dataven": head["ft__pdata"][:10],
            "edeb": total if total > 0 else Decimal(0), "ecred": -total if total < 0 else Decimal(0),
            "edebf": done if total > 0 else Decimal(0), "ecredf": -done if total < 0 else Decimal(0),
            "erec_after_cutoff": after.get(stamp, Decimal(0)), "ultrec": last.get(stamp, ""),
            "synthetic": 0,
        })

    first = min(row["datalc"] for row in rows)
    opening = date.fromisoformat(first) - timedelta(days=1)
    rng = random.Random(seed)
    for number, ((no, estab), name) in enumerate(sorted(customers.items(), key=lambda item: int(item[0][0])), 1):
        value = Decimal(0) if rng.random() < 1 / 3 else Decimal(rng.uniform(50, 3000)).quantize(CENT)
        if value == 0:
            continue
        rows.append({
            "ccstamp": "SYNTH-SI-{:03d}".format(number), "no": no, "estab": estab, "nome": name,
            "origem": "SI", "cmdesc": "Saldo inicial", "nmdoc": "", "nrdoc": 0,
            "datalc": opening.isoformat(), "dataven": (opening + timedelta(days=31)).isoformat(),
            "edeb": value, "ecred": Decimal(0), "edebf": Decimal(0), "ecredf": Decimal(0),
            "erec_after_cutoff": Decimal(0), "ultrec": "", "synthetic": 1,
        })
    rows.sort(key=lambda row: (int(row["no"]), row["datalc"], row["ccstamp"]))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--billing", type=Path, default=BILLING)
    parser.add_argument("--receipts", type=Path, default=RECEIPTS)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cutoff", default="2020-09-30", help="Last receipt date counted as settled")
    parser.add_argument("--seed", type=int, default=20261202)
    args = parser.parse_args()
    date.fromisoformat(args.cutoff)
    if args.output.exists():
        parser.exit(1, "Error: output already exists; choose a new output filename.\n")
    rows = build(read(args.billing), read(args.receipts), args.cutoff, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=COLUMNS, delimiter=";", lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)
    open_rows = [row for row in rows if row["edeb"] - row["edebf"] > CENT or row["ecred"] - row["ecredf"] > CENT]
    metadata = {
        "format_version": 1, "generator": "src/make_current_account.py", "data_class": "synthetic",
        "seed": args.seed, "cutoff": args.cutoff,
        "billing_sha256": sha256(args.billing), "receipts_sha256": sha256(args.receipts),
        "output_sha256": sha256(args.output), "rows": len(rows),
        "document_rows": sum(row["origem"] == "FT" for row in rows),
        "opening_rows": sum(row["origem"] == "SI" for row in rows),
        "open_rows": len(open_rows), "customers": len({row["no"] for row in rows}),
    }
    metadata_path = args.output.with_suffix(".metadata.json")
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: metadata[key] for key in ("rows", "document_rows", "opening_rows", "open_rows", "customers")}))


if __name__ == "__main__":
    main()
