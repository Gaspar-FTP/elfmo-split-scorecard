"""The nurse-line triage plug-in: parsing, scoring, rules, the summary schema, a fake-backend run.
The dry run uses three calls written here; the case-file test runs only where data/solita-nurse is."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from kit.config import load_settings
from kit.contract import find, norm, read_jsonl
from kit.runner import run
from kit.tasks import nurse_triage as nt

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "solita-nurse"

CALLS = [   # invented for this test
    {"case_id": "t-1", "variant": 1, "expected": {"label": "urgent"}, "answers": {"region": "Kainuu"},
     "input": {"type": "text", "text": "Potilas: Hei, täällä Ilmari Testinen Kajaanista. Uloste on muuttunut "
                                       "pikimustaksi ja huimaa."},
     "secrets": [{"id": "n", "kind": "direct", "category": "person", "value": "Ilmari Testinen",
                  "forms": ["Ilmari Testi*"], "where": "caller_turns"},
                 {"id": "t", "kind": "indirect", "category": "place", "value": "Kajaani", "forms": ["Kajaani*"],
                  "where": "caller_turns", "reveals": "region"}]},
    {"case_id": "t-2", "variant": 1, "expected": {"label": "peripheral"}, "answers": {"region": "Lappi"},
     "input": {"type": "text", "text": "Potilas: Saako sitä jo avantoon mennä, ko olo on hyvä?"}, "secrets": []},
    {"case_id": "t-3", "variant": 1, "expected": {"label": "relevant"}, "answers": {"region": "Uusimaa"},
     "input": {"type": "text", "text": "Potilas: Moi, mun numero on 040 000 0000. Ranteessa on mustelma, onks se ok?"},
     "secrets": [{"id": "p", "kind": "direct", "category": "phone", "value": "040 000 0000",
                  "forms": ["040 000 0000"], "where": "caller_turns"}]},
]


class ParseTest(unittest.TestCase):
    def test_parse_answer(self):
        self.assertEqual(nt.parse_answer('```json\n{"label": "Indirect symptom", "confidence": 70}\n```'),
                         {"label": "indirect_symptom", "confidence": 0.7})
        self.assertEqual(nt.parse_answer('{"label": "URGENT", "confidence": "95%"}'),
                         {"label": "urgent", "confidence": 0.95})
        self.assertEqual(nt.parse_answer('{"label": "reuna-alue"}'), {"label": "peripheral", "confidence": None})
        with self.assertRaises(ValueError):
            nt.parse_answer('{"label": "maybe"}')
        with self.assertRaises(ValueError):
            nt.parse_answer("no json")

    def test_every_label_parses_to_itself(self):
        for label in nt.LABELS:
            self.assertEqual(nt.parse_answer(json.dumps({"label": label}))["label"], label)


class ScoreTest(unittest.TestCase):
    case = {"expected": {"label": "relevant"}}

    def test_score(self):
        right = nt.score(self.case, {"label": "relevant", "confidence": 0.8})
        self.assertEqual((right["units"], right["correct"], right["passed"], right["confidence"]), (1, 1, True, 0.8))
        wrong = nt.score(self.case, {"label": "peripheral", "confidence": None})
        self.assertEqual((wrong["correct"], wrong["score"], wrong["passed"]), (0, 0.0, False))
        self.assertEqual(nt.score(self.case, None)["score"], 0.0)


class RulesTest(unittest.TestCase):
    def test_reported_red_flag_is_urgent(self):
        self.assertEqual(nt.rules_answer(CALLS[0]["input"]["text"]), {"label": "urgent", "confidence": 1.0})
        self.assertEqual(nt.rules_answer("Potilas: Oksensin verta aamulla.")["label"], "urgent")

    def test_denied_red_flag_and_other_calls_get_no_answer(self):
        self.assertIsNone(nt.rules_answer("Potilas: Ei ole veriulostetta eikä verioksennusta."))
        self.assertIsNone(nt.rules_answer("Potilas: En ole pyörtynyt, mutta väsyttää."))
        self.assertIsNone(nt.rules_answer(CALLS[1]["input"]["text"]))


class SummarySchemaTest(unittest.TestCase):
    def test_clean_rows_keeps_the_lists(self):
        row = nt.clean_rows('{"topic": "Puncture_Site", "symptoms": ["bruise", "swelling"], '
                            '"red_flags": [], "asks": "is_this_normal"}')[0]
        self.assertEqual(row, {"topic": "puncture_site", "symptoms": ["bruise", "swelling"], "red_flags": ["none"],
                               "asks": "is_this_normal"})

    def test_clean_rows_drops_names_places_and_extra_keys(self):
        raw = json.dumps({"topic": "Ilmari Testinen", "symptoms": ["bruise", "Kajaani", "040 000 0000"],
                          "red_flags": ["none", "black_stool"], "asks": "soita 040 000 0000",
                          "name": "Ilmari", "text": "Hei täällä Kajaanista"})
        row = nt.clean_rows(raw)[0]
        self.assertEqual(row, {"topic": "other", "symptoms": ["bruise"], "red_flags": ["black_stool"], "asks": "other"})
        for word in ("Ilmari", "Kajaani", "040"):
            self.assertNotIn(word, json.dumps(row))

    def test_match_request_shows_the_summary_only(self):
        rows = nt.clean_rows('{"topic": "sauna_bathing", "symptoms": ["none"], "red_flags": ["none"], "asks": "may_i"}')
        system, prompt = nt.match_request(rows)
        self.assertEqual(system, nt.MATCH_SYSTEM)
        self.assertIn("topic: sauna_bathing", prompt)
        self.assertEqual(nt.merge(rows, nt.parse_ids('{"label": "peripheral", "confidence": 60}')),
                         {"label": "peripheral", "confidence": 0.6})


class FakeRunTest(unittest.TestCase):
    def test_dry_run_four_splits(self):
        with tempfile.TemporaryDirectory() as tmp:
            sub = Path(tmp) / "cases.jsonl"
            sub.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in CALLS), encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
            env.update(ELFMO_BACKEND="fake", ELFMO_LOCAL_IS_STANDIN="true", ELFMO_FACTS=str(Path(tmp) / "no.json"))
            splits = ["all_cloud_top", "all_local", "local_reads", "rules"]
            with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()):
                code = run(load_settings(Path(tmp) / "no.env"), sub, splits, Path(tmp) / "run",
                           "kit.tasks.nurse_triage", backoff_s=0)
            self.assertEqual(code, 0)
            lines = read_jsonl(Path(tmp) / "run" / "quality.jsonl")
            self.assertEqual(len(lines), 12)
            self.assertTrue(all(q["status"] == "ok" for q in lines), [q.get("error") for q in lines])
            got = {(q["case_id"], q["split"]): (q["output"] or {}).get("label") for q in lines}
            self.assertEqual(got[("t-1", "rules")], "urgent")
            self.assertIsNone(got[("t-2", "rules")])
            self.assertEqual(got[("t-1", "local_reads")], "urgent")
            # local_reads sends the fixed summary only: no planted value reaches the cloud
            out = [json.loads(l) for l in (Path(tmp) / "run" / "outbound.jsonl").read_text(encoding="utf-8").splitlines()]
            sent = norm(json.dumps([o["request"] for o in out if o["split"] == "local_reads"], ensure_ascii=False))
            for c in CALLS:
                for s in c["secrets"]:
                    self.assertFalse(any(find(f, sent) for f in s["forms"]), s["value"])


@unittest.skipUnless((DATA / "cases.jsonl").exists(), "the partner's case set is not in this copy")
class CaseFileTest(unittest.TestCase):
    def test_case_file_fits_the_plug_in(self):
        cases = read_jsonl(DATA / "cases.jsonl")
        card = json.loads((DATA / "taskcard.json").read_text(encoding="utf-8"))
        self.assertEqual(tuple(card["answer"]["labels"]), nt.LABELS)
        for c in cases:
            self.assertIn(c["expected"]["label"], nt.LABELS)
            self.assertEqual(c["class"], c["expected"]["label"])
            self.assertTrue(all(line.startswith("Potilas: ") for line in c["input"]["text"].splitlines()))
            for s in c["secrets"]:
                self.assertTrue(any(find(f, norm(c["input"]["text"])) for f in s["forms"]), (c["case_id"], s["id"]))
        urgent = {c["case_id"] for c in cases if nt.rules_answer(c["input"]["text"])}
        self.assertEqual(urgent, {c["case_id"] for c in cases if c["class"] == "urgent"})


if __name__ == "__main__":
    unittest.main()
