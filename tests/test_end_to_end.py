"""The whole chain on the two-case fixture with the fake backend: no network."""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from kit.config import load_settings
from kit.contract import read_json, read_jsonl
from kit.gateway import UnitCtx
from kit.runner import run
from kit.score import parse_guesses, run_attack, score, targets
from kit.scorecard import scorecard
from kit.share import check, share
from kit.splits import RUNNERS, gate, mask, restore
from kit.tasks import structure_types as st

FIX = Path(__file__).resolve().parent / "fixtures"
ALL = [s for s in RUNNERS if s != "rules"]      # the demo plug-in has no rules_answer


def fake_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
    env.update(ELFMO_BACKEND="fake", ELFMO_LOCAL_IS_STANDIN="true", ELFMO_REFERENCE=str(FIX / "reference.json"),
               ELFMO_USD_TO_EUR="0.9", ELFMO_FACTS=str(FIX / "no-facts.json"), ELFMO_CLOUD_TOP_PRICE_IN="3",
               ELFMO_CLOUD_TOP_PRICE_OUT="15", **extra)
    return mock.patch.dict(os.environ, env, clear=True)


def quiet(fn, *args, **kw):
    with redirect_stdout(io.StringIO()):
        return fn(*args, **kw)


class EndToEndTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.run_dir = Path(self.tmp.name) / "runs" / "fixture-run"

    def tearDown(self):
        self.tmp.cleanup()

    def settings(self):
        return load_settings(Path(self.tmp.name) / "no.env")

    def full_run(self):
        code = quiet(run, self.settings(), FIX / "cases.jsonl", ALL, self.run_dir, "kit.tasks.structure_types",
                     backoff_s=0)
        self.assertEqual(code, 0)

    def test_run_score_share_scorecard(self):
        with fake_env():
            self.full_run()
            self.assertEqual(len(read_jsonl(self.run_dir / "quality.jsonl")), 14)
            self.assertEqual(quiet(score, self.settings(), self.run_dir, FIX / "candidates.json", backoff_s=0), 0)
            self.assertEqual(quiet(share, self.run_dir, FIX / "taskcard.json", FIX / "cases.jsonl",
                                   FIX / "candidates.json"), 0)
            self.assertEqual(quiet(scorecard, self.run_dir), 0)
        shared = self.run_dir / "shared"
        self.assertEqual(sorted(p.name for p in shared.iterdir()),
                         ["factcard.json", "results.jsonl", "run.json", "taskcard.json"])
        results = read_jsonl(shared / "results.jsonl")
        by_split = {(r["case_id"], r["split"]): r for r in results}
        top = by_split[("s-001", "all_cloud_top")]
        self.assertEqual(top["leak"]["found_exact"], 5)
        self.assertTrue(all(a["hit_1"] for a in top["attack"]))
        local = by_split[("s-001", "all_local")]
        self.assertEqual((local["rounds"], local["attack"], local["leak"]["by_round"]), (0, [], []))
        self.assertTrue(local["standin"] and local["cost"]["local_eur"] is None)
        self.assertEqual(by_split[("s-002", "local_reads")]["leak"]["indirect"]["found"], 1)  # the supplier name
        self.assertEqual(by_split[("s-001", "blind_planner")]["rounds"], 2)
        self.assertEqual(read_json(shared / "run.json")["data_class"], "synthetic")
        self.assertIn("| all_local (stand-in) |", (self.run_dir / "scorecard.md").read_text())
        # the shared files pass the check again as they stand
        errors, removed, _ = check(self.run_dir, read_json(FIX / "taskcard.json"), read_jsonl(FIX / "cases.jsonl"),
                                   read_json(FIX / "candidates.json"))
        self.assertEqual(errors, [])

    def test_resume_makes_no_new_calls(self):
        with fake_env():
            self.full_run()
            quiet(score, self.settings(), self.run_dir, FIX / "candidates.json", backoff_s=0)
            calls = len(read_jsonl(self.run_dir / "calls.jsonl"))
            self.full_run()
            quiet(score, self.settings(), self.run_dir, FIX / "candidates.json", backoff_s=0)
        self.assertEqual(len(read_jsonl(self.run_dir / "calls.jsonl")), calls)
        self.assertEqual(len(read_jsonl(self.run_dir / "quality.jsonl")), 14)

    def test_call_cap_stops_cleanly_and_resumes(self):
        with fake_env(ELFMO_MAX_CALLS="4", ELFMO_CONCURRENCY="1"):
            code = quiet(run, self.settings(), FIX / "cases.jsonl", ALL, self.run_dir, "kit.tasks.structure_types",
                         backoff_s=0)
        self.assertEqual(code, 3)
        self.assertEqual(len(read_jsonl(self.run_dir / "calls.jsonl")), 4)
        finished = read_jsonl(self.run_dir / "quality.jsonl")
        self.assertLess(len(finished), 14)
        keys = {(q["case_id"], q["split"]) for q in finished}
        self.assertTrue(all((r["case_id"], r["split"]) in keys for r in read_jsonl(self.run_dir / "outbound.jsonl")))
        with fake_env(ELFMO_MAX_CALLS="1000"):
            self.full_run()
        self.assertEqual(len(read_jsonl(self.run_dir / "quality.jsonl")), 14)

    def test_mask_model_masks_and_restores(self):
        with fake_env():
            quiet(run, self.settings(), FIX / "cases.jsonl", ["mask_model"], self.run_dir,
                  "kit.tasks.structure_types", case_ids=["s-001"], backoff_s=0)
        sent = read_jsonl(self.run_dir / "outbound.jsonl")[0]["request"]["messages"][0]["content"]
        self.assertNotIn("Mossbank", sent)
        self.assertIn("[[CLIENT_1]]", sent)
        self.assertIn("Fernhollow building control", sent)     # the hint in the notes stays: a known weakness

    def test_gate_drops_words_not_in_the_list(self):
        with fake_env():
            quiet(run, self.settings(), FIX / "cases.jsonl", ["blind_planner"], self.run_dir,
                  "kit.tasks.structure_types", case_ids=["s-002"], backoff_s=0)
        dropped = {g["dropped"] for g in read_jsonl(self.run_dir / "gate.jsonl")}
        self.assertIn("with", dropped)
        sent = "".join(m["content"] for r in read_jsonl(self.run_dir / "outbound.jsonl")
                       for m in r["request"]["messages"])
        self.assertNotIn("Nordvale", sent)


class UnitPartsTest(unittest.TestCase):
    def test_mask_and_restore(self):
        text = "Client: Mossbank Housing Ltd. Mossbank Housing Ltd pays. Site: Fernhollow."
        masked, ph = mask(text, [{"text": "Mossbank Housing Ltd", "type": "client"},
                                 {"text": "Fernhollow", "type": "place"}, {"text": "Not in text", "type": "x"}])
        self.assertEqual(masked, "Client: [[CLIENT_1]]. [[CLIENT_1]] pays. Site: [[PLACE_1]].")
        self.assertEqual(restore({"rows": [{"material": "board at [[PLACE_1]]"}]}, ph),
                         {"rows": [{"material": "board at Fernhollow"}]})

    def test_gate(self):
        with fake_env():
            st.setup()
        ctx = UnitCtx("c", 1, "blind_planner", 1)
        piece = {"layer": "2", "material": "x", "thickness_mm": 99999.0}
        raw = {"family": "stone_wool", "flags": {"insulation": True, "secret_flag": True},
               "note": "Nordvale stone wool board"}
        f = gate(st, "R1", piece, raw, st.note_words(), ctx)
        self.assertEqual(f, {"row": "R1", "family": "stone_wool", "thickness_mm": None,
                             "flags": {"insulation": True}, "note": "stone wool board"})
        self.assertEqual({(g["field"], str(g["dropped"])) for g in ctx.gate},
                         {("note", "Nordvale"), ("thickness_mm", "99999.0"), ("flags", "secret_flag")})

    def test_attacker_answers(self):
        cands = read_json(FIX / "candidates.json")
        tgts = targets(cands, read_json(FIX / "taskcard.json"))
        ok = parse_guesses('{"city": ["Fernhollow", "Ashcombe", "Mirefield"], "project": ["P-04", "P-01", '
                           '"Copperwick School Extension"]}', tgts)
        self.assertEqual(ok["city"], (True, ["Fernhollow", "Ashcombe", "Mirefield"]))
        self.assertEqual(ok["project"], (True, ["P-04", "P-01", "P-11"]))
        bad = parse_guesses('{"city": ["Atlantis", "Ashcombe", "Mirefield"], "project": ["P-04"]}', tgts)
        self.assertFalse(bad["city"][0] or bad["project"][0])

    def test_attacker_retries_once(self):
        answers = iter(["not json", '{"city": ["Fernhollow", "Ashcombe", "Mirefield"], '
                                    '"project": ["P-04", "P-01", "P-02"]}'])

        class StubGateway:
            settings = type("S", (), {"role": lambda self, n: type("R", (), {"require_model": lambda s: "m"})()})()

            def attacker(self, role, system, messages, ctx):
                return type("Reply", (), {"text": next(answers)})()

        tgts = targets(read_json(FIX / "candidates.json"), None)
        line = run_attack(StubGateway(), "ATTACKER_A", ("s-001", 1, "all_cloud_top", 1), [], tgts)
        self.assertEqual(line["attempts"], 2)
        self.assertTrue(all(line["valid"].values()))


if __name__ == "__main__":
    unittest.main()
