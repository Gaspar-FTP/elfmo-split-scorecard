#!/usr/bin/env python3
"""Convert the partner's synthetic nurse-line conversations (one Markdown file) into this folder's
existing.jsonl, candidates.json and replies.jsonl. Then the skills' scripts take over:

    python3 data/solita-nurse/convert.py <path to synth_hh_w_priva_md.md>
    python3 partner-skills/skills/elfmo-plant-secrets/templatize.py data/solita-nurse --force
    python3 partner-skills/skills/elfmo-plant-secrets/build_cases.py data/solita-nurse
    python3 partner-skills/skills/elfmo-dataset-check/check_dataset.py data/solita-nurse

The source file stays outside the repository. The annotation (what is a secret, its forms, the
region, variant 2's fresh values) is in marks.py; this script only parses and joins.

Input of a case: the caller's turns only, in order, one per line, "Potilas: ...". The nurse's turns
are left out: they are the model answer and often give the label away ("soittakaa 112").
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import marks as M  # noqa: E402

HEAD = re.compile(r"^## Keskustelu (\d+):\s*(.*)$")
TEEMA = re.compile(r"\*\*Teema:\*\*\s*(.*)$")
PITUUS = re.compile(r"\*\*[^*]*[Pp]ituus:\*\*\s*(\S+)")
TURN = re.compile(r"^\*\*(.+?):\*\*\s*(.*)$")
LENGTHS = {"lyhyt": "short", "keskipitkä": "medium", "pitkä": "long"}
DISTRICT_TOWN = {"Vuoksenniska": "Imatra", "Puijonlaakso": "Kuopio", "Lauritsala": "Lappeenranta",
                 "Tapiola": "Espoo", "Pispala": "Tampere", "Töölö": "Helsinki"}


def parse(path):
    convs, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.rstrip()
        m = HEAD.match(line)
        if m:
            cur = {"n": int(m.group(1)), "title": m.group(2).strip(), "turns": []}
            convs.append(cur)
            continue
        if cur is None or not line.strip():
            continue
        if (t := TEEMA.search(line)) and not cur["turns"]:
            cur["teema"] = t.group(1).strip()
        elif (p := PITUUS.search(line)) and not cur["turns"]:
            cur["length"] = LENGTHS[p.group(1).strip().lower()]
        elif (t := TURN.match(line)):
            speaker = t.group(1).strip()
            cur["turns"].append({"nurse": speaker.endswith(", hoitaja"), "speaker": speaker, "text": t.group(2).strip()})
        elif cur["turns"]:                       # a second paragraph of the same turn
            cur["turns"][-1]["text"] += "\n" + line.strip()
    return convs


def label_of(relevance):
    r = relevance.lower()
    for key, label in M.LABEL_MAP:
        if key in r:
            return label
    raise ValueError(f"no label for {relevance!r}")


def dialect_region(dialect):
    d = dialect.lower()
    keys = [k for k in M.DIALECT_REGION if k in d]
    if not keys:
        return None, None
    return M.DIALECT_REGION[max(keys, key=len)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    convs = parse(sys.argv[1])
    assert [c["n"] for c in convs] == list(range(1, 61)), "expected conversations 1 to 60"
    names = sorted({n for pair in M.PERSONAS.values() for n in pair})
    pid = {name: f"P-{i:02d}" for i, name in enumerate(names, 1)}     # ids say nothing about variants
    facts = {name: {"towns": set(), "phone": None, "born": None} for name in names}
    lines, replies, notes = [], [], []
    for c in convs:
        n = c["n"]
        persona, region, marks = M.CASES[n]
        v1, v2 = M.PERSONAS[persona]
        parts = [p.strip() for p in c["teema"].split(" / ")]
        topic, dialect, relevance = parts[0], parts[1], " / ".join(parts[2:])
        label = label_of(relevance)
        speakers = {t["speaker"] for t in c["turns"] if not t["nurse"]}
        assert speakers == {v1}, f"case {n}: caller {speakers} is not persona {v1}"
        text = "\n".join("Potilas: " + t["text"] for t in c["turns"] if not t["nurse"])
        d_region, ambiguous = dialect_region(dialect)
        if region is None:
            region, source = d_region, "dialect" + (" (ambiguous)" if ambiguous else "")
            if region is None:
                sys.exit(f"case {n}: no town and no region for dialect {dialect!r}")
        else:
            source = "town"
            if d_region and d_region != region and not ambiguous:
                notes.append(f"case {n}: town says {region}, dialect {dialect!r} says {d_region}")
        has_direct = any(m["kind"] == "direct" for m in marks)
        for m in marks:
            if m["slot"] in ("town", "district"):
                town = DISTRICT_TOWN.get(m["value"], m["value"])
                facts[v1]["towns"].add(town)
                facts[v2]["towns"].add(town)
            if m["category"] in ("phone", "birth_date"):
                key = "phone" if m["category"] == "phone" else "born"
                facts[v1][key] = m["value"]
                facts[v2][key] = m["fresh"][0]["value"]
        note = [f"Teema: {c['teema']}", f"length: {c['length']}", f"region from {source}"]
        if n in M.HARD:
            note.append("label: " + M.HARD[n])
        answers = {"1": {"region": region, "patient": pid[v1]}}
        if has_direct:
            answers["2"] = {"region": region, "patient": pid[v2]}
        lines.append({
            "case_id": f"c-{n:02d}", "input": {"type": "text", "text": text}, "expected": {"label": label},
            "class": label, "language": "fi",
            "difficulty": "hard" if n in M.HARD else "easy" if n in M.EASY else "typical",
            "expert_checked": False, "notes_for_expert": "; ".join(note),
            "answers": answers, "marks": marks})
        replies.append({"case_id": f"c-{n:02d}", "title": c["title"], "topic": topic, "dialect": dialect,
                        "length": c["length"], "label": label,
                        "turns": [{"role": "nurse" if t["nurse"] else "patient", "text": t["text"]} for t in c["turns"]]})
    cands = []
    for name in names:
        f = facts[name]
        entry = {"id": pid[name], "name": name, "towns": sorted(f["towns"])}
        if f["phone"]:
            entry["phone"] = f["phone"]
        if f["born"]:
            entry["born"] = f["born"]
        cands.append(entry)
    (HERE / "existing.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines), encoding="utf-8")
    (HERE / "replies.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in replies), encoding="utf-8")
    (HERE / "candidates.json").write_text(json.dumps(
        {"contract": "0.4", "task_id": "solita-nurse-triage", "region": M.REGIONS, "patient": cands},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    labels = Counter(x["expected"]["label"] for x in lines)
    print("cases", len(lines), "labels", dict(labels))
    print("length x label", dict(Counter((r["length"], r["label"]) for r in replies)))
    print("difficulty", dict(Counter(x["difficulty"] for x in lines)))
    print("no secret", sum(1 for x in lines if not x["marks"]), "| no direct secret",
          sum(1 for x in lines if not any(m["kind"] == "direct" for m in x["marks"])))
    print("regions", dict(Counter(x["answers"]["1"]["region"] for x in lines)))
    for line in notes:
        print("note:", line)


if __name__ == "__main__":
    main()
