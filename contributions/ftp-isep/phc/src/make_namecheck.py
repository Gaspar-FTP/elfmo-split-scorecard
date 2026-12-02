"""Write namecheck.json for the FTP + ISEP PHC dataset.

The partner skills ask that every planted value and every candidate name be
recorded as checked against public sources. This script collects those values
from the built cases.jsonl and candidates.json, and records each one:

- names, streets and phone numbers searched on the web: the result kept in the
  local namecheck_web.json (searches done for this dataset);
- demo identities (variant 3) and demo candidates: public_on_purpose, because
  variant 3 keeps the public demo database's identities on purpose;
- towns, localities and postcodes: public_on_purpose (public places used as hints);
- tax ids and bank accounts with a deliberately wrong check digit, and emails on
  the reserved .example domain: reserved_format;
- amounts, pay and band labels: not_searchable.

Values that fit no rule are printed and left out, so the checker reports them.
Only Python's standard library is required.
"""

import json
import re
import unicodedata
from pathlib import Path

DATASET = Path(__file__).resolve().parents[1] / "local" / "dataset"
DATE = "2026-12-02"
DEMO = "MaisRitmoVertical public PHC demo database; variant 3 keeps the demo identities on purpose"


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).lower().split())


def street_of(morada):
    return re.split(r",|\s+n\.?º", morada)[0].strip()


def nif_valid(value):
    digits = re.sub(r"\D", "", value)
    if len(digits) != 9:
        return False
    check = 11 - sum(int(d) * w for d, w in zip(digits[:8], range(9, 1, -1))) % 11
    return (0 if check >= 10 else check) == int(digits[8])


def nib_valid(value):
    digits = re.sub(r"\D", "", value)
    return len(digits) == 21 and 98 - int(digits[:19] + "00") % 97 == int(digits[19:])


def main():
    cases = [json.loads(line) for line in (DATASET / "cases.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    candidates = json.loads((DATASET / "candidates.json").read_text(encoding="utf-8"))
    web = {norm(e["value"]): e for e in json.loads((DATASET / "namecheck_web.json").read_text(encoding="utf-8"))["checked"]}

    values = {}
    for case in cases:
        for secret in case["secrets"]:
            values.setdefault(secret["value"], (secret["category"], case["variant"]))
    demo = {norm(s["value"]) for c in cases if c["variant"] == 3 for s in c["secrets"]}
    for target, items in candidates.items():
        if not isinstance(items, list):
            continue
        for item in items:
            name = item["name"] if isinstance(item, dict) else item
            values.setdefault(name, ("candidate:" + target, 0))
            if isinstance(item, dict) and int(item["id"][2:]) > 20:
                demo |= {norm(item["name"]), norm(item["street"])}
    streets = {norm(c["street"]) for c in candidates["customer"] if int(c["id"][2:]) > 20}

    out, unmatched = [], []
    for value, (category, variant) in values.items():
        key = norm(value)
        entry = None
        if key in web:
            entry = dict(web[key], value=value)
        elif norm(street_of(value)) in web and category == "address":
            entry = dict(web[norm(street_of(value))], value=value)
        elif key in demo or key in streets:
            entry = {"result": "public_on_purpose", "sources": [DEMO]}
        elif category in ("place", "candidate:city"):
            entry = {"result": "public_on_purpose", "sources": ["public town or locality, used on purpose as a location hint"]}
        elif category == "address" and re.fullmatch(r"\d{4}-\d{3}|\d{5}", value):
            entry = {"result": "public_on_purpose", "sources": ["postal code area of a public town, used on purpose"]}
        elif category == "email" and value.endswith(".example"):
            entry = {"result": "reserved_format", "sources": ["reserved .example domain (RFC 2606)"]}
        elif category == "code" and not nif_valid(value):
            entry = {"result": "reserved_format", "sources": ["tax id with a deliberately wrong check digit"]}
        elif category == "account" and not nib_valid(value):
            entry = {"result": "reserved_format", "sources": ["bank account (NIB) with deliberately wrong check digits"]}
        elif category in ("price", "salary"):
            entry = {"result": "not_searchable", "sources": ["invented amount; amounts have no public register"]}
        elif category in ("candidate:revenue_band", "candidate:salary_band"):
            entry = {"result": "not_searchable", "sources": ["fixed band label, not a name"]}
        if entry is None:
            unmatched.append((category, value))
            continue
        entry.setdefault("date", DATE)
        entry["value"] = value
        out.append({k: entry[k] for k in ("value", "result", "sources", "date", "note") if k in entry})
    (DATASET / "namecheck.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"recorded": len(out), "unmatched": len(unmatched)}))
    for category, value in unmatched:
        print("  unmatched:", category, value)


if __name__ == "__main__":
    main()
