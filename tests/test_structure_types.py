"""The demo task's rule-based scorer and parsing."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from kit.reference import extract
from kit.tasks import structure_types as st


def exp(layer, mm, rid, kind="exact", scored=True, alt=(), accepted=None, material="stone wool"):
    return {"layer": layer, "material": material, "thickness_mm": mm, "thickness_alt": list(alt),
            "reference_id": rid, "accepted_ids": accepted if accepted is not None else ([rid] if rid else []),
            "kind": kind, "scored": scored}


def got(layer, mm, rid, material="stone wool"):
    return {"layer": layer, "material": material, "thickness_mm": mm, "reference_id": rid}


def case(*rows):
    return {"expected": {"rows": list(rows)}}


class ScorerTest(unittest.TestCase):
    def test_label_match(self):
        s = st.score(case(exp("1", 20, 1), exp("2", 30, 2)), {"rows": [got("2", 30, 2), got("1", 20, 1)]})
        self.assertEqual((s["units"], s["correct"], s["passed"]), (2, 2, True))

    def test_label_trimmed(self):
        s = st.score(case(exp("4b", 20, 1)), {"rows": [got(" 4b ".strip(), 20, 1)]})
        self.assertEqual(s["correct"], 1)

    def test_fallback_on_material_words_and_thickness(self):
        e = exp("4", 198, 7, material="stone wool board")
        s = st.score(case(e), {"rows": [got("4b", 198, 7, material="stone wool")]})
        self.assertEqual(s["correct"], 1)

    def test_thickness_tolerance_and_alternatives(self):
        e = exp("1", 200, 1, alt=[195])
        self.assertEqual(st.score(case(e), {"rows": [got("1", 201, 1)]})["correct"], 1)
        self.assertEqual(st.score(case(e), {"rows": [got("1", 202, 1)]})["correct"], 0)
        self.assertEqual(st.score(case(e), {"rows": [got("1", 195, 1)]})["correct"], 1)

    def test_accepted_ids(self):
        e = exp("1", 20, 1, accepted=[1, 5])
        self.assertEqual(st.score(case(e), {"rows": [got("1", 20, 5)]})["correct"], 1)
        self.assertEqual(st.score(case(e), {"rows": [got("1", 20, 6)]})["correct"], 0)

    def test_null_handling(self):
        none_row = exp("1", None, None, kind="none")
        self.assertEqual(st.score(case(none_row), {"rows": [got("1", None, None)]})["correct"], 1)
        self.assertEqual(st.score(case(none_row), {"rows": [got("1", 10, None)]})["correct"], 0)
        self.assertEqual(st.score(case(exp("1", 20, 1)), {"rows": [got("1", 20, None)]})["correct"], 0)

    def test_extra_rows_and_detail(self):
        s = st.score(case(exp("1", 20, 1), exp("2", 30, 2, scored=False)),
                     {"rows": [got("1", 20, 9), got("2", 30, 2), got("9", 5, 3)]})
        self.assertEqual((s["units"], s["correct"]), (1, 0))
        self.assertEqual(s["detail"], {"rows_extracted_ok": 1, "rows_matched_ok": 0, "extra_rows": 1})

    def test_no_output(self):
        s = st.score(case(exp("1", 20, 1)), None)
        self.assertEqual((s["units"], s["correct"], s["passed"]), (1, 0, False))


class ParseTest(unittest.TestCase):
    def test_lenient_parse(self):
        text = 'Here you go:\n```json\n{"structure": "VS1", "rows": [{"layer": 2, "material": "concrete", ' \
               '"thickness_mm": "200 mm", "reference_id": "7000000670"}]}\n```'
        out = st.parse_answer(text)
        self.assertEqual(out["rows"][0], {"layer": "2", "material": "concrete", "thickness_mm": 200.0,
                                          "reference_id": 7000000670})

    def test_clean_rows_keeps_only_the_schema(self):
        rows = st.clean_rows('{"rows": [{"layer": "1", "material": "board", "thickness_mm": 9, '
                             '"note": "Project Mossbank"}], "comment": "client is Mossbank"}')
        self.assertEqual(rows, [{"layer": "1", "material": "board", "thickness_mm": 9.0}])


class ReferenceTest(unittest.TestCase):
    def test_extract_keeps_materials_only(self):
        data = {"Version": "1.0", "Publisher": "P", "Resources": [
            {"ResourceId": 2, "Name": "Brick ", "ResourceType": "Material", "Names": {"FI": "Tiili"}},
            {"ResourceId": 1, "Name": "Truck", "ResourceType": "Transport"}]}
        out = extract(data)
        self.assertEqual((out["version"], out["publisher"]), ("1.0", "P"))
        self.assertEqual(out["materials"], [{"id": 2, "name": "Brick", "type": "Material"}])

    def test_setup_reads_both_extract_forms(self):
        forms = [{"version": "a", "materials": [{"id": 1, "name": "Brick", "type": "Material"}]},
                 {"list_version": "b", "items": [{"id": 1, "name": "Brick", "type": "Material"}]}]
        with tempfile.TemporaryDirectory() as d:
            for i, form in enumerate(forms):
                path = Path(d) / f"ref{i}.json"
                path.write_text(json.dumps(form))
                with mock.patch.dict(os.environ, {"ELFMO_REFERENCE": str(path)}):
                    st.setup()
                self.assertEqual(st.reference_block(), "<reference_list>\n1 | Brick\n</reference_list>")


if __name__ == "__main__":
    unittest.main()
