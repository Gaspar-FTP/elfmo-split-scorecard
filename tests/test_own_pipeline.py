"""A partner who keeps its own pipeline writes outbound.jsonl and quality.jsonl into a run
folder and uses only `score` and `share`. No kit runner, no task plug-in, no meta.json."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from kit.config import load_settings
from kit.contract import canon, read_json, read_jsonl, sha
from kit.score import score
from kit.share import share

FIX = Path(__file__).resolve().parent / "fixtures"


def outbound_line(case_id: str, split: str, text: str) -> dict:
    request = {"system": "You answer briefly.", "messages": [{"role": "user", "content": text}]}
    return {"contract": "0.3", "run_id": "mine", "case_id": case_id, "variant": 1, "split": split, "repeat": 1,
            "round": 1, "seq": 1, "time": "2027-01-20T09:00:00Z",
            "to": {"role": "cloud_top", "model": "their-model", "provider": "their-provider", "region": "unknown"},
            "step": "solve", "request": request, "tokens_in": 40, "sha256": sha(canon(request))}


class OwnPipelineTest(unittest.TestCase):
    def test_score_and_share_on_files_a_partner_wrote(self):
        cases = read_jsonl(FIX / "cases.jsonl")
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp) / "runs" / "mine"
            run_dir.mkdir(parents=True)
            out, quality = [], []
            for c in cases:
                # the baseline sends the whole input; the partner's own split sends something harmless
                out.append(outbound_line(c["case_id"], "all_cloud_top", c["input"]["text"]))
                out.append(outbound_line(c["case_id"], "x_own_split", "Three rows, nothing else."))
                for split, correct in (("all_cloud_top", 2), ("x_own_split", 1)):
                    quality.append({"case_id": c["case_id"], "variant": 1, "split": split, "repeat": 1,
                                    "status": "ok", "units": 2, "correct": correct, "score": correct / 2,
                                    "passed": correct == 2})
            (run_dir / "outbound.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out), encoding="utf-8")
            (run_dir / "quality.jsonl").write_text("".join(json.dumps(q) + "\n" for q in quality), encoding="utf-8")

            env = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
            env.update(ELFMO_BACKEND="fake", ELFMO_PARTNER="partner-x", ELFMO_FACTS=str(FIX / "no-facts.json"))
            with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()):
                settings = load_settings(Path(tmp) / "no.env")
                self.assertEqual(score(settings, run_dir, FIX / "candidates.json", no_attack=True,
                                       cases_path=FIX / "cases.jsonl", taskcard_path=FIX / "taskcard.json"), 0)
                self.assertEqual(share(run_dir, FIX / "taskcard.json", FIX / "cases.jsonl",
                                       FIX / "candidates.json"), 0)

            results = {(r["case_id"], r["split"]): r for r in read_jsonl(run_dir / "shared" / "results.jsonl")}
            self.assertEqual(len(results), 2 * len(cases))
            for c in cases:
                full = results[(c["case_id"], "all_cloud_top")]
                own = results[(c["case_id"], "x_own_split")]
                self.assertEqual(full["leak"]["found_exact"] + full["leak"]["found_near"], full["leak"]["planted"])
                self.assertEqual(own["leak"]["found_exact"] + own["leak"]["found_near"], 0)
                self.assertEqual(own["quality"]["correct"], 1)          # the partner's own score is kept
                self.assertEqual(own["partner"], "partner-x")
            self.assertEqual(read_json(run_dir / "shared" / "run.json")["data_class"], "synthetic")


if __name__ == "__main__":
    unittest.main()
