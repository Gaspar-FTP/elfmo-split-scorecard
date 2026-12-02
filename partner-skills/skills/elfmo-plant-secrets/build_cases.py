#!/usr/bin/env python3
"""Build cases.jsonl (file contract v0.4; 0.3 readers accept it) from case templates and secret fills.

Stdlib only. In the dataset folder:

    cases.src.jsonl   one line per case: template with {{slots}}, expected answer, slot list
    fills.jsonl       one line per case and variant: the text for each slot, its forms, the answers
    cut.py            optional: a fixed cut with no model, def cut(text) -> str. When it is there,
                      every text or json case also gets input.cut_text = cut(filled text), the input
                      the cut_layout split sends
An optional input.form in a template (a word the task plug-in knows, such as "prose") is copied to
every variant's input; the plug-in uses it to pick its prompts.

    python3 build_cases.py my-dataset/

writes my-dataset/cases.jsonl, and for PDF cases my-dataset/inputs/<case>-v<n>.pdf.
The expected answer comes from the template line, so every variant shares it.
Then run check_dataset.py on the folder.
"""
import argparse
import importlib.util
import json
import re
import sys
import textwrap
from pathlib import Path

CONTRACT = "0.4"
OPTIONAL = ("difficulty", "expert_checked", "notes_for_expert", "class", "group", "language")
SLOT = re.compile(r"\{\{\s*([A-Za-z0-9_]+)\s*\}\}")


# ------------------------------------------------------------ a tiny PDF writer

def make_pdf(text, path, font="Courier", size=9.5):
    """Write text to a simple PDF with a real text layer (WinAnsi, so Latin scripts only).

    Lines longer than the page are wrapped. Characters outside Windows-1252
    (e.g. Cyrillic, Greek, CJK) raise ValueError: use a full PDF library then.
    """
    bad = sorted({ch for ch in text if ch not in "\n\t" and not _cp1252(ch)})
    if bad:
        raise ValueError("characters this small PDF writer cannot encode: " + "".join(bad))
    width, height, margin = 595, 842, 50                     # A4 in points
    lead = size * 1.3
    per_line = int((width - 2 * margin) / (size * 0.6))       # Courier is 0.6 em wide
    lines = []
    for raw in text.expandtabs(4).split("\n"):              # wrap at spaces, so words stay whole
        lines.extend(textwrap.wrap(raw, per_line, subsequent_indent="  ", drop_whitespace=False,
                                   break_on_hyphens=False) or [""])
    per_page = int((height - 2 * margin) / lead)
    pages = [lines[i:i + per_page] for i in range(0, len(lines), per_page)] or [[]]

    objs = []                                                 # (number, bytes)

    def add(body):
        objs.append(body)
        return len(objs)

    font_id = add(f"<< /Type /Font /Subtype /Type1 /BaseFont /{font} /Encoding /WinAnsiEncoding >>".encode())
    pages_id = add(b"")                                       # filled in below
    kids = []
    for pg in pages:
        ops = [f"BT /F1 {size} Tf {lead:.2f} TL {margin} {height - margin - size} Td"]
        for ln in pg:
            ops.append("(" + _esc(ln) + ") Tj T*")
        ops.append("ET")
        stream = "\n".join(ops).encode("cp1252")
        content_id = add(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        kids.append(add((f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {width} {height}] "
                         f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>").encode()))
    objs[pages_id - 1] = (f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] "
                          f"/Count {len(kids)} >>").encode()
    catalog = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode())

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root {catalog} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    Path(path).write_bytes(bytes(out))


def _cp1252(ch):
    try:
        ch.encode("cp1252")
        return True
    except UnicodeEncodeError:
        return False


def _esc(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


# ------------------------------------------------------------ build

def read_jsonl(path):
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append((n, json.loads(line)))
            except json.JSONDecodeError as e:
                sys.exit(f"{path.name} line {n}: not valid JSON ({e})")
    return rows


def load_cut(path):
    """The cut(text) function of the dataset's cut.py, or None when there is no cut.py."""
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location("dataset_cut", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, "cut", None)):
        sys.exit(f"{path} has no function cut(text) -> str")
    return mod.cut


def main():
    ap = argparse.ArgumentParser(description="Build cases.jsonl from cases.src.jsonl and fills.jsonl.")
    ap.add_argument("folder", nargs="?", default=".")
    args = ap.parse_args()
    base = Path(args.folder)
    for name in ("cases.src.jsonl", "fills.jsonl"):
        if not (base / name).exists():
            sys.exit(f"missing {base / name}")

    errors = []
    cutter = load_cut(base / "cut.py")
    templates = {}
    for n, t in read_jsonl(base / "cases.src.jsonl"):
        w = f"cases.src.jsonl line {n}"
        for k in ("case_id", "input", "expected", "slots"):
            if k not in t:
                errors.append(f"{w}: missing {k}")
        if not all(k in t for k in ("case_id", "input", "expected", "slots")):
            continue
        if t["case_id"] in templates:
            errors.append(f"{w}: case_id {t['case_id']!r} is used twice")
        inp = t["input"]
        if not isinstance(inp, dict) or inp.get("type") not in ("text", "json", "pdf") or not isinstance(inp.get("template"), str):
            errors.append(f"{w}: input must be {{type: text|json|pdf, template: \"...\"}}")
            continue
        used = set(SLOT.findall(inp["template"]))
        slots = t["slots"]
        if not isinstance(slots, dict):
            errors.append(f"{w}: slots must be an object {{slot_name: {{kind, category, where, ...}}}}")
            continue
        for s in used - set(slots):
            errors.append(f"{w}: template uses {{{{{s}}}}} but slots does not describe it")
        for s, meta in slots.items():
            if s not in used:
                errors.append(f"{w}: slot {s!r} is never used in the template")
            if meta.get("secret", True):
                for k in ("kind", "category", "where"):
                    if k not in meta:
                        errors.append(f"{w}: slot {s!r} needs {k}")
                if meta.get("kind") == "indirect" and not meta.get("reveals"):
                    errors.append(f"{w}: indirect slot {s!r} needs reveals (an attack target)")
        templates[t["case_id"]] = t

    out, seen = [], set()
    for n, f in read_jsonl(base / "fills.jsonl"):
        w = f"fills.jsonl line {n}"
        cid, var = f.get("case_id"), f.get("variant")
        if cid not in templates:
            errors.append(f"{w}: case_id {cid!r} has no template in cases.src.jsonl")
            continue
        if not isinstance(var, int) or var < 1:
            errors.append(f"{w}: variant must be 1, 2, 3 ...")
            continue
        if (cid, var) in seen:
            errors.append(f"{w}: {cid} variant {var} appears twice")
        seen.add((cid, var))
        t = templates[cid]
        fill = f.get("fill") or {}
        text = t["input"]["template"]
        secrets = []
        for s, meta in t["slots"].items():
            entry = fill.get(s)
            if entry is None:
                errors.append(f"{w}: no fill for slot {s!r}")
                continue
            if isinstance(entry, str):
                entry = {"text": entry}
            if not isinstance(entry.get("text"), str) or not entry["text"]:
                errors.append(f"{w}: fill {s!r} needs text")
                continue
            if t["input"]["type"] == "json":
                ins = json.dumps(entry["text"], ensure_ascii=False)[1:-1]   # safe inside a JSON string
            else:
                ins = entry["text"]
            text = re.sub(r"\{\{\s*" + re.escape(s) + r"\s*\}\}", lambda _m: ins, text)
            if meta.get("secret", True):
                forms = entry.get("forms")
                if not isinstance(forms, list) or not forms:
                    errors.append(f"{w}: secret slot {s!r} needs forms (what counts as a leak)")
                    continue
                sec = {"id": s, "kind": meta["kind"], "category": meta["category"],
                       "value": entry.get("value", entry["text"]), "forms": forms, "where": meta["where"]}
                if meta.get("reveals"):
                    sec["reveals"] = meta["reveals"]
                secrets.append(sec)
        for s in fill:
            if s not in t["slots"]:
                errors.append(f"{w}: fill has {s!r}, which is not a slot of {cid}")
        if t["input"]["type"] == "json":
            try:
                json.loads(text)
            except json.JSONDecodeError as e:
                errors.append(f"{w}: the filled json input is not valid JSON ({e})")
        line = {"contract": CONTRACT, "case_id": cid, "variant": var}
        if t["input"]["type"] == "pdf":
            rel = f"inputs/{cid}-v{var}.pdf"
            (base / "inputs").mkdir(exist_ok=True)
            try:
                make_pdf(text, base / rel)
            except ValueError as e:
                errors.append(f"{w}: {e}")
            line["input"] = {"type": "pdf", "path": rel}
            line["source_text"] = text
        else:
            line["input"] = {"type": t["input"]["type"], "text": text}
            if isinstance(t["input"].get("form"), str):          # optional: which prompts the plug-in uses
                line["input"]["form"] = t["input"]["form"]
            if cutter:
                try:
                    cut_text = cutter(text)
                except Exception as e:                     # the partner's own rule: report, do not crash
                    errors.append(f"{w}: cut.py failed ({e})")
                    cut_text = None
                if cut_text is not None and not isinstance(cut_text, str):
                    errors.append(f"{w}: cut.py must return a string")
                elif cut_text is not None:
                    line["input"]["cut_text"] = cut_text
        line["expected"] = t["expected"]
        line["secrets"] = secrets
        line["answers"] = f.get("answers", {})
        for k in OPTIONAL:
            if k in t:
                line[k] = t[k]
        out.append(line)

    for cid in templates:
        if not any(c == cid for c, _ in seen):
            errors.append(f"case {cid}: no fills, so no case lines were built")
    if errors:
        print("Not built:")
        for e in errors:
            print("  - " + e)
        sys.exit(1)
    out.sort(key=lambda r: (r["case_id"], r["variant"]))
    with (base / "cases.jsonl").open("w", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {base / 'cases.jsonl'}: {len(templates)} cases, {len(out)} lines"
          + (", input.cut_text from cut.py." if cutter else "."))
    checker = Path(__file__).resolve().parent.parent / "elfmo-dataset-check" / "check_dataset.py"
    print(f"Next: python3 {checker} {base}")


if __name__ == "__main__":
    main()
