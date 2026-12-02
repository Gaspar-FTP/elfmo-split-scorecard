"""Prompt selection by case form: prose cases get the prose prompts, SMACO (drawing) cases keep theirs."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from kit.config import load_settings
from kit.contract import read_json, read_jsonl, sha
from kit.runner import case_task, prompt_hashes, run
from kit.splits import MASK_SYSTEM
from kit.tasks import scam_check
from kit.tasks import structure_types as st

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent / "fixtures"
SMACO = ROOT / "data" / "cases" / "cases.jsonl"
PROSE = ROOT / "data" / "text-set" / "cases.jsonl"

# The drawing prompts as used in rounds 3 and 5 (runs/r3/meta.json): they must not change.
DRAWING_HASHES = {
    "findings": "165cdbdecc7313eb009d81de82bcbfbc89979266f45fff7159c0d2a6bf475625",
    "mask": "a97c828f29ebe7853d0ab9bb5ad7cb73249ad865636aa2a647eac1e2abe56792",
    "match": "c030cb4a01a08ba1c97a535bcbdff3ca50c6a4a1a93cd843200702f47313d5ba",
    "plan": "0b6ee380be823adc8b0a6fc90901f0415676a7197dba425104f67a7656069970",
    "read": "758bba79243a21a238a9d0348acdedda91f142303babf0fa964dc72f5cfe1c46",
    "solve": "f5d7ec7eec62510b73a109f9c9d11194d8a23d3548ea52cb9b42a89ff9a7326b",
}
DRAWING_WORDS = ("drawing", "sheet")


def fake_env():
    env = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
    env.update(ELFMO_BACKEND="fake", ELFMO_LOCAL_IS_STANDIN="true", ELFMO_REFERENCE=str(FIX / "reference.json"),
               ELFMO_USD_TO_EUR="0.9", ELFMO_FACTS=str(FIX / "no-facts.json"))
    return mock.patch.dict(os.environ, env, clear=True)


class FormTest(unittest.TestCase):
    def test_form_from_case(self):
        self.assertEqual(st.prompt_form({"input": {"type": "text", "text": "x"}}), "drawing")
        self.assertEqual(st.prompt_form({"input": {"type": "text", "text": "x", "form": "prose"}}), "prose")
        with self.assertRaises(ValueError):
            st.prompt_form({"case_id": "c", "input": {"type": "text", "text": "x", "form": "minutes"}})

    def test_smaco_cases_keep_the_drawing_prompts(self):
        cases = read_jsonl(SMACO)
        self.assertTrue(cases)
        for c in cases:
            view = case_task(st, c)
            self.assertEqual(view.form, "drawing")
            self.assertEqual(view.solve_request(c["input"]["text"])[0], st.SOLVE_SYSTEM)
            self.assertEqual(view.read_request("t"), st.read_request("t"))
            self.assertFalse(hasattr(view, "MASK_SYSTEM"))       # the kit's own mask prompt
        self.assertEqual(prompt_hashes(st, cases), DRAWING_HASHES)

    def test_prose_cases_get_the_prose_prompts(self):
        cases = read_jsonl(PROSE)
        self.assertEqual(len(cases), 36)
        for c in cases:
            view = case_task(st, c)
            self.assertEqual(view.form, "prose")
            system, prompt = view.solve_request(c["input"]["text"])
            self.assertEqual(system, st.SOLVE_PROSE)
            self.assertTrue(prompt.endswith("Document:\n" + c["input"]["text"]))
            self.assertEqual(view.read_request("t"), (st.READ_PROSE, "Document:\nt"))
            self.assertEqual(view.MASK_SYSTEM, st.MASK_PROSE)
            self.assertIn("this document describes", view.plan_request(3)[1])
            self.assertEqual(view.plan_request(3)[0], st.PLAN_PROSE)
            self.assertEqual(view.findings_request("p", [])[0], st.FINDINGS_PROSE)
        for name, text in {**st.prompts("prose"), "mask": st.MASK_PROSE}.items():
            for word in DRAWING_WORDS:
                self.assertNotIn(word, text.lower(), f"prose prompt {name} mentions {word!r}")
        hashes = prompt_hashes(st, cases)
        self.assertEqual(sorted(hashes), sorted(f"prose/{n}" for n in DRAWING_HASHES))
        self.assertEqual(hashes["prose/solve"], sha(st.SOLVE_PROSE))
        self.assertEqual(hashes["prose/match"], DRAWING_HASHES["match"])   # match never named the input
        for name in ("solve", "read", "plan", "findings", "mask"):
            self.assertNotEqual(hashes[f"prose/{name}"], DRAWING_HASHES[name])

    def test_the_rest_of_the_task_is_shared(self):
        view = st.for_case({"input": {"form": "prose"}})
        self.assertIs(view.score, st.score)
        self.assertIs(view.parse_answer, st.parse_answer)
        self.assertIs(view.clean_rows, st.clean_rows)
        self.assertEqual(view.FAMILIES, st.FAMILIES)
        self.assertEqual(view.TASK_ID, st.TASK_ID)

    def test_mixed_run_names_both_sets(self):
        cases = read_jsonl(SMACO)[:1] + read_jsonl(PROSE)[:1]
        hashes = prompt_hashes(st, cases)
        self.assertEqual({k: hashes[k] for k in DRAWING_HASHES}, DRAWING_HASHES)
        self.assertIn("prose/solve", hashes)

    def test_plugin_without_forms(self):
        self.assertIs(case_task(scam_check, {"input": {"form": "prose"}}), scam_check)
        hashes = prompt_hashes(scam_check, [{"input": {}}])
        self.assertEqual(hashes["mask"], sha(getattr(scam_check, "MASK_SYSTEM", MASK_SYSTEM)))
        self.assertFalse(any("/" in k for k in hashes))


class ProseRunTest(unittest.TestCase):
    """A fake-backend run on cases marked prose: every system prompt sent is a prose one."""

    def test_run_sends_prose_prompts(self):
        with tempfile.TemporaryDirectory() as tmp, fake_env():
            run_dir = Path(tmp) / "run"
            cases = Path(tmp) / "cases.jsonl"
            # the fixture cases (rows the fake backend can read), marked as prose
            lines = read_jsonl(FIX / "cases.jsonl")
            for c in lines:
                c["input"]["form"] = "prose"
            cases.write_text("".join(json.dumps(c) + "\n" for c in lines))
            with redirect_stdout(io.StringIO()):
                code = run(load_settings(Path(tmp) / "no.env"), cases,
                           ["all_cloud_top", "cut_layout", "mask_model", "local_reads", "blind_planner"],
                           run_dir, "kit.tasks.structure_types", backoff_s=0)
            self.assertEqual(code, 0)
            prose = {st.SOLVE_PROSE, st.READ_PROSE, st.MATCH_SYSTEM, st.PLAN_PROSE, st.FINDINGS_PROSE, st.MASK_PROSE}
            sent = [m["request"]["system"] for name in ("outbound", "standin")
                    for m in read_jsonl(run_dir / f"{name}.jsonl")]
            self.assertTrue(sent)
            self.assertLessEqual(set(sent), prose)
            self.assertIn(st.MASK_PROSE, sent)
            self.assertIn(st.PLAN_PROSE, sent)
            meta = read_json(run_dir / "meta.json")
            self.assertEqual(meta["prompts"]["prose/solve"], sha(st.SOLVE_PROSE))
            self.assertNotIn("solve", meta["prompts"])
            statuses = {q["split"]: q["status"] for q in read_jsonl(run_dir / "quality.jsonl")}
            self.assertEqual(set(statuses.values()), {"ok"}, statuses)


if __name__ == "__main__":
    unittest.main()
