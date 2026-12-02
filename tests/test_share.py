"""The pre-share check, on the contract's example files."""
import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from kit.contract import read_json, read_jsonl
from kit.share import check, check_words, share

EXAMPLES = Path(__file__).resolve().parents[1] / "docs" / "contract-examples"


class ShareCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.run = Path(self.tmp.name)
        for name in ("results.jsonl", "factcard.json", "run.json", "outbound.jsonl"):
            shutil.copyfile(EXAMPLES / name, self.run / name)
        self.taskcard = read_json(EXAMPLES / "taskcard.json")
        self.cases = read_jsonl(EXAMPLES / "cases.jsonl")
        self.candidates = read_json(EXAMPLES / "candidates.json")

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, name, change):
        path = self.run / name
        if name.endswith(".jsonl"):
            lines = read_jsonl(path)
            change(lines)
            path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines), encoding="utf-8")
        else:
            obj = read_json(path)
            change(obj)
            path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")

    def errors(self):
        return check(self.run, self.taskcard, self.cases, self.candidates)[0]

    def test_clean_set_passes(self):
        self.assertEqual(self.errors(), [])

    def test_planted_secret_in_a_shared_file_fails(self):
        self.edit("factcard.json", lambda f: f["models"][0].update(model_version="Naavakoivunkujan malli"))
        errs = self.errors()
        self.assertTrue(any("secret s2" in e for e in errs), errs)

    def test_right_answers_candidate_name_fails(self):
        self.taskcard["description"] = "Checked on As Oy Tampereen Kaarnaraita."
        errs = self.errors()
        self.assertTrue(any("answer to project" in e for e in errs), errs)

    def test_not_synthetic_fails(self):
        self.edit("run.json", lambda r: r.update(data_class="real"))
        self.assertIn("synthetic", self.errors()[0])

    def test_unknown_field_is_stripped(self):
        self.edit("results.jsonl", lambda ls: ls[0].update(private_note="x"))
        errors, removed, texts = check(self.run, self.taskcard, self.cases, self.candidates)
        self.assertEqual(errors, [])
        self.assertIn("results.private_note", removed)
        self.assertNotIn("private_note", texts["results.jsonl"])

    def test_counts_must_agree(self):
        self.edit("run.json", lambda r: r["coverage"][0].update(lines=5))
        self.assertTrue(any("coverage" in e for e in self.errors()))

    def test_fixed_words(self):
        self.edit("results.jsonl", lambda ls: ls[0].update(status="done"))
        self.assertTrue(any("status" in e for e in self.errors()))

    def test_share_writes_nothing_when_a_check_fails(self):
        self.edit("run.json", lambda r: r.update(data_class="real"))
        tc = self.run / "taskcard.json"
        tc.write_text(json.dumps(self.taskcard), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            code = share(self.run, tc, EXAMPLES / "cases.jsonl", EXAMPLES / "candidates.json")
        self.assertEqual(code, 1)
        self.assertFalse((self.run / "shared").exists())

    def test_home_only_fields_of_0_4_are_stripped(self):
        self.edit("results.jsonl", lambda ls: (ls[0]["quality"].update(confidence=0.8), ls[0].update(seconds_local=1.2)))
        self.edit("factcard.json", lambda f: f["models"][0].update(device=[{"class": "laptop_cpu"}]))
        self.taskcard["rules"].update(quality_min=[{"name": "q", "metric": "mean_score", "min": 0.8}],
                                      volume={"cases_per_month": 1000}, why={"quality_min": "our target"},
                                      local_device={"classes": ["laptop_cpu"]})
        errors, removed, texts = check(self.run, self.taskcard, self.cases, self.candidates)
        self.assertEqual(errors, [])
        for path in ("results.quality.confidence", "results.seconds_local", "factcard.models[].device",
                     "taskcard.rules.quality_min", "taskcard.rules.volume", "taskcard.rules.why",
                     "taskcard.rules.local_device"):
            self.assertIn(path, removed)
        for word in ("confidence", "seconds_local", "device", "quality_min", "cases_per_month", "our target"):
            self.assertNotIn(word, "".join(texts.values()))
        self.assertIn("quality_floor", texts["taskcard.json"])         # the 0.3 rules stay

    def test_answer_word_and_answer_labels_of_0_4_1_are_stripped(self):
        clean = check(self.run, self.taskcard, self.cases, self.candidates)[2]
        self.edit("results.jsonl", lambda ls: [x["quality"].update(answer="legit", confidence=0.9) for x in ls])
        self.taskcard["answer"] = {"key": "label", "labels": ["scam", "legit"]}
        errors, removed, texts = check(self.run, self.taskcard, self.cases, self.candidates)
        self.assertEqual(errors, [])
        self.assertIn("results.quality.answer", removed)
        self.assertIn("taskcard.answer", removed)
        self.assertEqual(texts, clean)                                  # the shared files do not change at all

    def test_nested_values_under_plain_fields_are_stripped(self):
        self.edit("factcard.json", lambda f: f["models"][0].update(sources=[{"url": "x", "note": "hidden"}],
                                                                   sees={"all_cloud_top": {"extra": 1}}))
        self.taskcard["language"] = {"code": "fi", "secret_note": "hidden"}
        errors, removed, texts = check(self.run, self.taskcard, self.cases, self.candidates)
        self.assertIn("factcard.models[].sources", removed)
        self.assertIn("factcard.models[].sees.all_cloud_top", removed)
        self.assertIn("taskcard.language", removed)
        self.assertNotIn("hidden", "".join(texts.values()))

    def test_new_split_names_pass_the_fixed_word_check(self):
        lines = [{"split": "rules", "status": "ok"}, {"split": "local_first", "status": "ok"}]
        self.assertEqual(check_words(lines, {}, {}), [])


if __name__ == "__main__":
    unittest.main()
