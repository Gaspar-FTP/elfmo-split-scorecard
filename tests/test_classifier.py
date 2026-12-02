"""The classifier backend (a local text classifier as the local model), with a fake pipeline: no download."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from kit import classifier
from kit.classifier import ClassifierBackend, parse_labels
from kit.config import ConfigError, RoleConfig, load_settings
from kit.contract import read_jsonl
from kit.runner import run
from kit.suggest import local_seconds
from kit.tasks import scam_check

DATA = Path(__file__).resolve().parent.parent / "data" / "scam-example"


def cfg(**kw):
    base = dict(name="LOCAL", backend="classifier", model="some/sms-classifier", base_url=None, api_key=None,
                price_in=None, price_out=None, thinking="off", standin=False, labels="LABEL_0=legit,LABEL_1=scam")
    base.update(kw)
    return RoleConfig(**base)


class FakeTokenizer:
    def __call__(self, text, truncation=True):
        return {"input_ids": list(range(len(text.split()) + 2))}


class FakePipe:
    """Says scam when the text has a link, else legit; the probabilities sum to 1."""
    tokenizer = FakeTokenizer()

    def __init__(self, nested=False):
        self.nested, self.seen = nested, []

    def __call__(self, text, truncation=True):
        self.seen.append(text)
        p = 0.9 if "http" in text else 0.2
        out = [{"label": "LABEL_1", "score": p}, {"label": "LABEL_0", "score": 1 - p}]
        return [out] if self.nested else out


def fake_loader(pipe):
    return lambda model: (pipe, pipe.tokenizer)


class BackendTest(unittest.TestCase):
    def test_parse_labels(self):
        self.assertEqual(parse_labels(" LABEL_0 = legit, LABEL_1=scam ,bad"), {"LABEL_0": "legit", "LABEL_1": "scam"})
        self.assertEqual(parse_labels(None), {})

    def test_answer_word_confidence_and_tokens(self):
        for nested in (False, True):
            pipe = FakePipe(nested)
            b = ClassifierBackend(cfg(), 5, loader=fake_loader(pipe))
            r = b.complete("ignored", [{"role": "user", "content": "pay now at https://x.test/a"}])
            ans = json.loads(r.text)
            self.assertEqual((ans["label"], ans["confidence"]), ("scam", 0.9))
            self.assertEqual(ans["scores"], {"scam": 0.9, "legit": 0.1})
            self.assertEqual((r.tokens_in, r.tokens_out, r.cost_usd, r.provider), (6, 0, 0.0, "local-cpu"))
            self.assertEqual(pipe.seen, ["pay now at https://x.test/a"])

    def test_unmapped_label_passes_through(self):
        b = ClassifierBackend(cfg(labels=None), 5, loader=fake_loader(FakePipe()))
        self.assertEqual(json.loads(b.complete("", [{"role": "user", "content": "hi"}]).text)["label"], "LABEL_0")

    def test_classifier_text_drops_the_sender(self):
        self.assertEqual(scam_check.classifier_text("From: +358 40 1\nHello there"), "Hello there")

    def test_local_time_without_decode_speed(self):
        profile = {"prefill_tok_per_s": 100, "decode_tok_per_s": None}
        self.assertAlmostEqual(local_seconds(profile, 50, 0), 0.5)
        self.assertIsNone(local_seconds(profile, 50, 10))       # a chat model's output needs a decode speed


class RunTest(unittest.TestCase):
    def env(self, tmp):
        env = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
        env.update(ELFMO_BACKEND="fake", ELFMO_LOCAL_BACKEND="classifier", ELFMO_LOCAL_MODEL="some/sms-classifier",
                   ELFMO_LOCAL_LABELS="LABEL_0=legit,LABEL_1=scam", ELFMO_BLOCKLIST=str(DATA / "blocklist.json"),
                   ELFMO_FACTS=str(Path(tmp) / "no.json"))
        return mock.patch.dict(os.environ, env, clear=True)

    def test_all_local_with_a_classifier(self):
        pipe = FakePipe()
        with tempfile.TemporaryDirectory() as tmp, self.env(tmp), \
                mock.patch.object(classifier, "hf_pipeline", fake_loader(pipe)):
            cases = Path(tmp) / "cases.jsonl"
            cases.write_text("".join(l + "\n" for l in (DATA / "cases.jsonl").read_text().splitlines()[:4]))
            with redirect_stdout(io.StringIO()):
                code = run(load_settings(Path(tmp) / "no.env"), cases, ["all_local", "rules"], Path(tmp) / "run",
                           "kit.tasks.scam_check", backoff_s=0)
            self.assertEqual(code, 0)
            lines = [q for q in read_jsonl(Path(tmp) / "run" / "quality.jsonl") if q["split"] == "all_local"]
            self.assertEqual(len(lines), 4)
            for q in lines:
                self.assertEqual(q["status"], "ok")
                self.assertIn(q["output"]["label"], ("scam", "legit"))
                self.assertIn(q["confidence"], (0.9, 0.8))
                self.assertFalse(q["standin"])
                self.assertEqual(q["cloud_messages"], 0)
            self.assertFalse(any(t.startswith("From:") for t in pipe.seen))      # only the message body is read
            calls = read_jsonl(Path(tmp) / "run" / "calls.jsonl")
            self.assertEqual({(c["zone"], c["step"], c["provider"]) for c in calls}, {("local", "classify", "local-cpu")})
            self.assertFalse((Path(tmp) / "run" / "outbound.jsonl").exists()
                             and (Path(tmp) / "run" / "outbound.jsonl").read_text().strip())

    def test_only_all_local(self):
        with tempfile.TemporaryDirectory() as tmp, self.env(tmp):
            with self.assertRaises(ConfigError):
                run(load_settings(Path(tmp) / "no.env"), DATA / "cases.jsonl", ["mask_model"], Path(tmp) / "run",
                    "kit.tasks.scam_check", backoff_s=0)


if __name__ == "__main__":
    unittest.main()


class NoTargetsTest(unittest.TestCase):
    """A task with no attack targets makes no attacker calls, even with attackers configured."""

    def test_no_attacker_calls(self):
        from kit.score import score
        pipe = FakePipe()
        with tempfile.TemporaryDirectory() as tmp:
            env = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
            env.update(ELFMO_BACKEND="fake", ELFMO_LOCAL_BACKEND="classifier", ELFMO_LOCAL_MODEL="m",
                       ELFMO_LOCAL_LABELS="LABEL_0=legit,LABEL_1=scam", ELFMO_BLOCKLIST=str(DATA / "blocklist.json"),
                       ELFMO_FACTS=str(Path(tmp) / "no.json"), ELFMO_ATTACKER_A_MODEL="a", ELFMO_ATTACKER_B_MODEL="b")
            with mock.patch.dict(os.environ, env, clear=True), \
                    mock.patch.object(classifier, "hf_pipeline", fake_loader(pipe)), redirect_stdout(io.StringIO()):
                cases = Path(tmp) / "cases.jsonl"
                cases.write_text("".join(l + "\n" for l in (DATA / "cases.jsonl").read_text().splitlines()[:3]))
                settings = load_settings(Path(tmp) / "no.env")
                self.assertEqual(run(settings, cases, ["all_local", "all_cloud_top"], Path(tmp) / "run",
                                     "kit.tasks.scam_check", backoff_s=0), 0)
                self.assertEqual(score(settings, Path(tmp) / "run", DATA / "candidates.json",
                                       taskcard_path=DATA / "taskcard.json", backoff_s=0), 0)
            calls = read_jsonl(Path(tmp) / "run" / "calls.jsonl")
            self.assertFalse([c for c in calls if c["role"] == "attacker"])
