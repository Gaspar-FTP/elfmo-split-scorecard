"""`python -m kit fetch-reference`: a compact extract of the public CO2data.fi list.

The list is not shipped with the kit. The extract keeps materials only (id, name,
type) plus the list version, the publisher and the fetch date.
"""
import json
import urllib.request
from datetime import date
from pathlib import Path

URL = "https://co2data.fi/api/co2data_construction.json"


def extract(data: dict) -> dict:
    materials = [r for r in data.get("Resources", []) if r.get("ResourceType") == "Material"]
    return {"source": URL, "version": data.get("Version"), "publisher": data.get("Publisher"),
            "fetched": date.today().isoformat(),
            "materials": [{"id": r["ResourceId"], "name": (r.get("Name") or "").strip(), "type": r["ResourceType"]}
                          for r in sorted(materials, key=lambda r: r["ResourceId"])]}


def fetch_reference(out: Path) -> int:
    req = urllib.request.Request(URL, headers={"User-Agent": "split-scorecard-kit"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    ref = extract(data)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(ref, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: {len(ref['materials'])} materials, list version {ref['version']}")
    return 0
