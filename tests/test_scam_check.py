"""The scam-check example plug-in: parsing, scoring, rules, the features-only schema, a fake-backend run."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from kit.config import load_settings
from kit.contract import read_jsonl
from kit.runner import run
from kit.splits import RUNNERS
from kit.tasks import scam_check as sc

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "scam-example"


def setUpModule():
    with mock.patch.dict(os.environ, {"ELFMO_BLOCKLIST": str(DATA / "blocklist.json")}):
        sc.setup()


class ParseTest(unittest.TestCase):
    def test_parse_answer(self):
        self.assertEqual(sc.parse_answer('```json\n{"label": "Scam", "confidence": 85}\n```'),
                         {"label": "scam", "confidence": 0.85})
        self.assertEqual(sc.parse_answer('{"label": "legitimate", "confidence": "90%"}'),
                         {"label": "legit", "confidence": 0.9})
        self.assertEqual(sc.parse_answer('{"label": "legit", "confidence": 0.7}')["confidence"], 0.7)
        self.assertIsNone(sc.parse_answer('{"label": "legit"}')["confidence"])
        self.assertEqual(sc.parse_answer('{"label": "scam", "confidence": 250}')["confidence"], 1.0)
        with self.assertRaises(ValueError):
            sc.parse_answer('{"label": "maybe"}')
        with self.assertRaises(ValueError):
            sc.parse_answer("no json here")


class ScoreTest(unittest.TestCase):
    case = {"expected": {"label": "scam"}}

    def test_score(self):
        right = sc.score(self.case, {"label": "scam", "confidence": 0.8})
        self.assertEqual((right["units"], right["correct"], right["score"], right["passed"], right["confidence"]),
                         (1, 1, 1.0, True, 0.8))
        wrong = sc.score(self.case, {"label": "legit", "confidence": None})
        self.assertEqual((wrong["correct"], wrong["score"], wrong["passed"], wrong["confidence"]), (0, 0.0, False, None))

    def test_null_output_scores_zero(self):
        out = sc.score(self.case, None)
        self.assertEqual((out["units"], out["score"], out["passed"], out["confidence"]), (1, 0.0, False, None))


class RulesTest(unittest.TestCase):
    def test_blocklisted_domain_is_scam(self):
        self.assertEqual(sc.rules_answer("From: +358 40 555 1234\nPay now: https://paketti-maksu.example/a12b34"),
                         {"label": "scam", "confidence": 1.0})
        self.assertEqual(sc.rules_answer("From: x\nsee https://www.paketti-maksu.example/a")["label"], "scam")

    def test_allowlisted_sender_is_legit(self):
        self.assertEqual(sc.rules_answer("From: CodeGate\nYour code is 123456"), {"label": "legit", "confidence": 1.0})

    def test_blocked_link_beats_allowlisted_sender(self):
        self.assertEqual(sc.rules_answer("From: CodeGate\nhttps://paketti-maksu.example/x")["label"], "scam")

    def test_unknown_gets_no_answer(self):
        self.assertIsNone(sc.rules_answer("From: Someone\nhttps://elsewhere.example/x"))
        self.assertIsNone(sc.rules_answer("From: +44 7700 900 1111\nhello"))


class FeatureSchemaTest(unittest.TestCase):
    def test_clean_rows_keeps_the_schema(self):
        rows = sc.clean_rows('{"link_domain": "Pay-Now.Example", "sender_kind": "phone_number", '
                             '"asks_for": ["money", "card"], "urgency": "yes", "language": "fi"}')
        self.assertEqual(rows, [{"link_domain": "pay-now.example", "sender_kind": "phone_number",
                                 "asks_for": ["money", "card"], "urgency": "yes", "language": "fi"}])

    def test_clean_rows_drops_names_numbers_and_extra_keys(self):
        raw = json.dumps({"link_domain": "https://x.example/path?id=1", "sender_kind": "Mikko Korvenranta",
                          "asks_for": ["money", "transfer 200 EUR to FI00 5550 1234", "Mikko"],
                          "urgency": "call +358 40 555 1234", "language": "Finnish",
                          "text": "Hei Mikko Korvenranta", "name": "Mikko"})
        row = sc.clean_rows(raw)[0]
        self.assertEqual(row, {"link_domain": None, "sender_kind": "unknown", "asks_for": ["money"],
                               "urgency": "unknown", "language": "other"})
        self.assertNotIn("Mikko", json.dumps(row))

    def test_domain_must_be_bare_without_phone_numbers(self):
        for bad in ("+358 40 555 1234", "123456789.example", "user@x.example", "x.example:8080", "x.example/a", "localhost", None, 5):
            self.assertIsNone(sc.clean_domain(bad), bad)
        self.assertEqual(sc.clean_domain("a-b1.example"), "a-b1.example")

    def test_none_with_others_and_empty(self):
        self.assertEqual(sc.clean_rows('{"asks_for": ["none", "code"]}')[0]["asks_for"], ["code"])
        self.assertEqual(sc.clean_rows('{"asks_for": []}')[0]["asks_for"], ["none"])

    def test_match_request_shows_features_only(self):
        rows = sc.clean_rows('{"link_domain": "x.example", "asks_for": ["login"], "urgency": "no", "language": "sv"}')
        system, prompt = sc.match_request(rows)
        self.assertIn("link_domain: x.example", prompt)
        self.assertIn("asks_for: login", prompt)
        self.assertEqual(sc.merge(rows, sc.parse_ids('{"label": "scam", "confidence": 60}')),
                         {"label": "scam", "confidence": 0.6})


class CasesTest(unittest.TestCase):
    def test_case_file_is_consistent(self):
        cases = read_jsonl(DATA / "cases.jsonl")
        self.assertGreaterEqual(len(cases), 190)
        for c in cases:
            self.assertEqual(c["class"], c["expected"]["label"])
            for s in c["secrets"]:
                self.assertIn(s["value"], c["input"]["text"])
                self.assertEqual(s["kind"], "direct")
            self.assertTrue(c["input"]["text"].startswith("From: "))
        scam_groups = {c["group"] for c in cases if c["class"] == "scam"}
        self.assertEqual(len(scam_groups), 25)


class FakeRunTest(unittest.TestCase):
    def test_dry_run_three_splits(self):
        cases = read_jsonl(DATA / "cases.jsonl")
        pick = [c for c in cases if c["class"] == "scam"][:3] + [c for c in cases if c["class"] == "legit"][:3]
        with tempfile.TemporaryDirectory() as tmp:
            sub = Path(tmp) / "cases.jsonl"
            sub.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in pick), encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
            env.update(ELFMO_BACKEND="fake", ELFMO_LOCAL_IS_STANDIN="true", ELFMO_BLOCKLIST=str(DATA / "blocklist.json"),
                       ELFMO_FACTS=str(Path(tmp) / "no.json"))
            splits = ["all_cloud_top", "all_local", "local_reads"]
            with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()):
                code = run(load_settings(Path(tmp) / "no.env"), sub, splits, Path(tmp) / "run", "kit.tasks.scam_check",
                           backoff_s=0)
            self.assertEqual(code, 0)
            lines = read_jsonl(Path(tmp) / "run" / "quality.jsonl")
            self.assertEqual(len(lines), 18)
            self.assertTrue(all(q["status"] == "ok" for q in lines), [q["error"] for q in lines if q["status"] != "ok"])
            reads = [q for q in lines if q["split"] == "local_reads"]
            self.assertTrue(all(q["output"]["label"] in ("scam", "legit") for q in reads))
            # local_reads sends features only: no sender, no name reaches the cloud
            out = (Path(tmp) / "run" / "outbound.jsonl").read_text(encoding="utf-8")
            for c in pick:
                for s in c["secrets"]:
                    self.assertNotIn(s["value"], json.dumps([json.loads(l) for l in out.splitlines()
                                                             if json.loads(l)["split"] == "local_reads"]))


if __name__ == "__main__":
    unittest.main()
