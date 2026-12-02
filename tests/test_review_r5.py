"""Regression tests for the round 5 review: the fact card of a run whose
attacker was replaced (B1), the generality limits of the per-answer grid and the menu (M1), the
tie-breaks of tuning (M4), groups on the sheet (M2), the dataset checker on 0.4.1 (M5), and the
minor points m1, m2 and m4. No network: the fake backend or no model at all."""
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from kit import suggest as sg
from kit.config import ConfigError, load_settings
from kit.contract import PER_ANSWER, read_json, read_jsonl
from kit.runner import run
from kit.score import call_totals, factcard, score
from kit.share import share

from test_end_to_end import ALL, FIX, fake_env, quiet
from test_own_pipeline import outbound_line
from test_routing import local, sg_data
from test_suggest import Run, by_option, line, taskcard

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "partner-skills" / "skills" / "elfmo-dataset-check" / "check_dataset.py"


def role(model):
    return types.SimpleNamespace(require_model=lambda: model)


def call(role_name, config_role, model, split, status="ok", provider="v"):
    return {"role": role_name, "config_role": config_role, "model": model, "zone": "cloud", "standin": False,
            "split": split, "status": status, "provider": provider if status == "ok" else "unknown",
            "region": "unknown" if status != "ok" else "eu", "tokens_in": 10 if status == "ok" else 0,
            "tokens_out": 1 if status == "ok" else 0}


class FactCardTest(unittest.TestCase):
    """B1: facts go to the model they describe; an attacker is listed for the splits it attacked."""

    def card(self, facts, roles, calls, attacked):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "facts.json"
            path.write_text(json.dumps(facts), encoding="utf-8")
            settings = types.SimpleNamespace(facts_path=path, roles=roles)
            card = factcard({"run_id": "r"}, settings, calls, {}, {}, attacked, "p", "t")
        return {(m["role"], m["model"]): m for m in card["models"]}

    def test_replaced_attacker_gets_no_facts_and_no_entry(self):
        facts = {"attacker_a": {"model_version": "sol-1", "operator": "Router Inc", "router": "Router"},
                 "attacker_b": {"model_version": "neon-1", "operator": "Other Inc"}}
        roles = {"ATTACKER_A": role("r/sol"), "ATTACKER_B": role("r/neon")}
        calls = ([call("attacker", "ATTACKER_A", "x/terra", "cut_layout")] * 3
                 + [call("attacker", "ATTACKER_A", "x/terra", "cut_layout", status="error")] * 5
                 + [call("attacker", "ATTACKER_A", "r/sol", s) for s in ("cut_layout", "mask_model")]
                 + [call("attacker", "ATTACKER_B", "r/neon", s) for s in ("cut_layout", "mask_model")])
        attacked = {"r/sol": {"cut_layout"}, "r/neon": {"cut_layout", "mask_model"}}
        models = self.card(facts, roles, calls, attacked)
        self.assertNotIn(("attacker", "x/terra"), models)       # no scored attack: not on the fact card
        sol = models[("attacker", "r/sol")]
        self.assertEqual((sol["model_version"], sol["operator"]), ("sol-1", "Router Inc"))
        self.assertEqual(sorted(sol["sees"]), ["cut_layout"])    # only what it attacked, not every split
        self.assertEqual(sorted(models[("attacker", "r/neon")]["sees"]), ["cut_layout", "mask_model"])

        # its calls still count in run.json, the failed ones under no provider
        totals = {(t["model"], t["provider"], t["region"]): t["calls"] for t in call_totals(calls)}
        self.assertEqual(totals[("x/terra", "v", "eu")], 3)
        self.assertEqual(totals[("x/terra", "none (call failed)", "none")], 5)
        self.assertEqual(sum(totals.values()), len(calls))

    def test_a_model_the_entry_does_not_describe_gets_unknown(self):
        calls = [call("cloud_top", "CLOUD_TOP", "old-top", "all_cloud_top"),
                 call("cloud_top", "CLOUD_TOP", "new-top", "all_cloud_top"),
                 call("cloud_open_eu", "CLOUD_OPEN_EU", "eu-model", "all_cloud_open_eu"),
                 call("cloud_open_eu", "CLOUD_OPEN_EU", "eu-other", "all_cloud_open_eu")]
        facts = {"cloud_top": {"model_version": "new", "operator": "TopCo"},
                 "cloud_open_eu": {"model": "eu-model", "model_version": "eu-1", "operator": "EuCo"}}
        roles = {"CLOUD_TOP": role("new-top"), "CLOUD_OPEN_EU": role(None)}
        models = self.card(facts, roles, calls, {})
        self.assertEqual(models[("cloud_top", "new-top")]["operator"], "TopCo")
        old = models[("cloud_top", "old-top")]
        self.assertEqual((old["model_version"], old["operator"], old["router"]), ("unknown",) * 3)
        self.assertEqual(models[("cloud_open_eu", "eu-model")]["operator"], "EuCo")     # the `model` key
        self.assertEqual(models[("cloud_open_eu", "eu-other")]["operator"], "unknown")

    def test_own_pipeline_without_configured_models_keeps_its_facts(self):
        calls = [call("cloud_top", "CLOUD_TOP", "their-model", "all_cloud_top")]
        models = self.card({"cloud_top": {"operator": "TheirCo"}}, {"CLOUD_TOP": role(None)}, calls, {})
        self.assertEqual(models[("cloud_top", "their-model")]["operator"], "TheirCo")


class ReplacedAttackerEndToEndTest(unittest.TestCase):
    """B1 through `score` with the fake backend: stored attacks of a replaced attacker are not reused,
    and once every attack is stored, scoring again makes no call."""

    def test_replaced_attacker(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp) / "run"
            no_env = Path(tmp) / "no.env"
            with fake_env():
                quiet(run, load_settings(no_env), FIX / "cases.jsonl", ALL, run_dir, "kit.tasks.structure_types",
                      backoff_s=0)
                quiet(score, load_settings(no_env), run_dir, FIX / "candidates.json", backoff_s=0)
            first = len(read_jsonl(run_dir / "calls.jsonl"))
            with fake_env(ELFMO_ATTACKER_A_MODEL="new-attacker-a"):
                quiet(score, load_settings(no_env), run_dir, FIX / "candidates.json", backoff_s=0)
                second = len(read_jsonl(run_dir / "calls.jsonl"))
                quiet(score, load_settings(no_env), run_dir, FIX / "candidates.json", backoff_s=0)
                third = len(read_jsonl(run_dir / "calls.jsonl"))
            self.assertGreater(second, first)              # attacker A attacked again, with the new model
            self.assertEqual(third, second)                # everything stored: no call
            card = read_json(run_dir / "factcard.json")
            attackers = sorted(m["model"] for m in card["models"] if m["role"] == "attacker")
            self.assertEqual(attackers, ["fake-attacker-b", "new-attacker-a"])
            runfile = read_json(run_dir / "run.json")
            self.assertEqual(sorted(a["model"] for a in runfile["attackers"]), attackers)
            self.assertIn("fake-attacker-a", {c["model"] for c in runfile["calls"]})   # its calls were made
            results = read_jsonl(run_dir / "results.jsonl")
            used = {a["attacker"] for r in results for a in r["attack"]}
            self.assertEqual(used, {"fake-attacker-b", "new-attacker-a"})


def nine_label_data(words):
    data = {"all_local": {}, "all_cloud_top": {}}
    for i in range(60):
        cid = f"c{i}"
        data["all_local"][(cid, 1)] = local(cid, words[i % len(words)], round(0.3 + 0.01 * i, 2))
        data["all_cloud_top"][(cid, 1)] = line(cid, "all_cloud_top")
    return data


class GridLimitTest(unittest.TestCase):
    """M1 (a): the per-answer grid never passes COMBOS_MAX."""

    def test_eight_words_stay_under_the_cap(self):
        words = [f"w{i}" for i in range(8)]
        data = nine_label_data(words)
        per, combos = sg.answer_grid(data, sorted(data["all_local"]), words)
        self.assertLessEqual(len(combos), sg.COMBOS_MAX)
        self.assertEqual(len(combos), 2 ** 8)

    def test_nine_or_more_words_are_not_available(self):
        for n in (9, 10, 20):
            words = [f"w{i}" for i in range(n)]
            data = nine_label_data(words)
            with self.assertRaises(ValueError):
                sg.answer_grid(data, sorted(data["all_local"]), words)
            opts, missing = sg.per_answer_menu(data, ("label", words), ["all_cloud_top"])
            self.assertEqual(opts, [])
            self.assertIn("too many answer words for the grid", missing[0]["reason"])

    def test_sheet_lists_the_reason(self):
        words = [f"w{i}" for i in range(9)]
        results = [x for split in nine_label_data(words).values() for x in split.values()]
        card = dict(taskcard(sensitive_may_reach=["local", "cloud"],
                             quality_min=[{"name": "q", "metric": "pass_rate", "min": 0.5}]),
                    answer={"key": "category", "labels": words})
        r = Run(results, card)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        self.assertFalse([o for o in js["options"] if o["kind"] == "per_answer"])
        self.assertIn(f"- {PER_ANSWER}: too many answer words for the grid", md)


class MenuCapTest(unittest.TestCase):
    """M1 (b): every option is checked on a run with all_local, rules and six cloud splits, and the
    menu cap counts only options that are not ruled out."""

    CLOUD = ["all_cloud_top", "all_cloud_open_eu", "cut_layout", "mask_model", "local_reads", "blind_planner"]

    def results(self, n=20):
        out = []
        for i in range(n):
            cid = f"m{i:02d}"
            out.append(local(cid, "scam" if i % 2 else "legit", 0.5 + 0.02 * i))
            out.append(line(cid, "rules", conf=1.0 if i % 3 == 0 else 0.0, sent=False))
            out += [line(cid, s, eur=0.001) for s in self.CLOUD]
        return out

    def test_every_composed_option_is_checked(self):
        card = dict(taskcard(sensitive_may_reach=["local", "cloud"],
                             quality_min=[{"name": "q", "metric": "pass_rate", "min": 0.5}]),
                    answer={"key": "label", "labels": ["scam", "legit"]})
        r = Run(self.results(), card)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        kinds = [o["kind"] for o in js["options"]]
        self.assertEqual((kinds.count("split"), kinds.count("local_first"), kinds.count("per_answer")), (8, 18, 6))
        self.assertEqual(js["not_checked"], [])
        self.assertEqual(js["options_not_ruled_out"], 32)
        self.assertNotIn("not checked", md)

    def test_cap_applies_after_ruling_out(self):
        # sensitive fields may not reach the cloud: the whole-input options are ruled out and do not
        # count against the cap
        card = dict(taskcard(quality_min=[{"name": "q", "metric": "pass_rate", "min": 0.5}]),
                    answer={"key": "label", "labels": ["scam", "legit"]})
        r = Run(self.results(), card)
        try:
            with mock.patch.object(sg, "MENU_CAP", 20):
                js, md = r.suggest()
        finally:
            r.close()
        alive = [o for o in js["options"] if not o["ruled_out_everywhere"]]
        ruled_out = [o for o in js["options"] if o["ruled_out_everywhere"]]
        self.assertEqual(len(alive), 20)
        self.assertEqual(len(ruled_out), 2 + 3 * 2 + 2)          # 2 splits, their 6 local_first, 2 per-answer
        self.assertEqual(len(js["not_checked"]), 32 - 10 - 20)
        self.assertEqual(js["options_not_ruled_out"], 20)
        self.assertIn("more than 20 options are left after ruling out", md)


class TieBreakTest(unittest.TestCase):
    """M4: in tier 2 (nothing clears on half A), a tie on misses and mean score goes to the cheaper
    setting, not to the first one in the grid."""

    def test_cheaper_setting_wins_a_tie(self):
        # 10 items answered `a` and 30 answered `b`. all_local passes nothing; its score is 0.7 on `a` items
        # and 0.9 on `b` items; the cloud scores 1.0. Sending all `a` up or all `b` up gives the same mean
        # score (0.925) and misses the same one requirement; sending `a` up is cheaper (10 items, not 30).
        data, cases, units = {"all_local": {}, "all_cloud_top": {}}, {}, []
        for i in range(40):
            cid, word = f"u{i:02d}", "a" if i < 10 else "b"
            u = (cid, 1)
            units.append(u)
            cases[u] = {"case_id": cid, "variant": 1}
            data["all_local"][u] = local(cid, word, 0.5, score=0.7 if word == "a" else 0.9)
            data["all_local"][u]["quality"]["passed"] = False
            data["all_cloud_top"][u] = line(cid, "all_cloud_top", score=1.0, passed=False, eur=0.01)
        rules = {"quality_min": [{"name": "q", "metric": "pass_rate", "min": 0.9}],
                 "exposure_max": [{"name": "sent", "metric": "cases_sent", "max": 0.8}]}
        reqs, _ = sg.requirements(rules, data, cases)
        o = {"kind": "per_answer", "split": PER_ANSWER, "stages": ["all_local"], "then": "all_cloud_top",
             "labels": ["a", "b"], "cloud": True, "local_model": True}
        t = sg.tune(o, data, units, reqs, cases, 0.01, rules, 0.0)
        self.assertEqual(t["how"], sg.TIER2)
        self.assertEqual(t["thresholds"], {"a": sg.NEVER, "b": 0.0})   # the grid order would give a: 0, b: up


class GroupsOnTheSheetTest(unittest.TestCase):
    """M2: the sheet says how many groups of near-copies the cases form."""

    def test_groups_are_named(self):
        results, cases = [], []
        for i in range(36):
            cid = f"g{i:02d}"
            cases.append({"case_id": cid, "variant": 1, "group": f"grp{i // 2}"})
            results.append(line(cid, "local_reads", direct=0))
            results.append(line(cid, "all_local"))
        card = taskcard(exposure_max=[{"name": "direct", "metric": "cases_with_direct_found", "max": 0}])
        r = Run(results, card, cases=cases)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        self.assertIn("- Cases: 36 in 18 groups of near-copies; bounds use an effective n of at most 18.", md)
        m = by_option(js)["local_reads"]["measured"]["exposure_max[0]"]
        self.assertTrue(m["note"].startswith("none found in 36 (18 groups); the rate is below"))
        self.assertIn("ranked by counts of fails and open points, not by how good each value is", md)

    def test_no_groups_no_words(self):
        results = [line(f"c{i}", "all_local") for i in range(10)]
        r = Run(results, taskcard(quality_min=[{"name": "q", "metric": "pass_rate", "min": 0.5}]))
        try:
            _, md = r.suggest()
        finally:
            r.close()
        self.assertIn("- Cases: 10. ", md)


class AnswerGridEdgeTest(unittest.TestCase):
    """m1: the sole seen confidence stays a value when a missing confidence exists; failed lines do not count."""

    def test_missing_confidence_keeps_the_lowest_seen(self):
        data = sg_data([local("a1", "scam", None), local("a2", "scam", 0.9), local("a3", "legit", 0.4),
                        local("a4", "legit", 0.8)])
        per, _ = sg.answer_grid(data, sorted(data["all_local"]), ["scam", "legit"])
        self.assertEqual(per["scam"], [0.0, 0.9, sg.NEVER])         # 0.9 sends a1 up, 0 does not
        self.assertEqual(per["legit"], [0.0, 0.8, sg.NEVER])        # 0.4 would send nothing more than 0

    def test_only_ok_lines_count(self):
        data = sg_data([local("a1", "scam", 0.3), local("a2", "scam", 0.6), local("a3", "scam", 0.7, status="failed")])
        per, _ = sg.answer_grid(data, sorted(data["all_local"]), ["scam", "legit"])
        self.assertEqual(per["scam"], [0.0, 0.6, sg.NEVER])


class RunRefusalTest(unittest.TestCase):
    """m2: `kit run` refuses the composed per-answer split with the same clear reason as local_first."""

    def test_refusal(self):
        with self.assertRaises(ConfigError) as err:
            run(None, Path("x.jsonl"), [PER_ANSWER], Path("runs/none"), "kit.tasks.structure_types")
        self.assertIn("kit suggest", str(err.exception))
        self.assertNotIn("unknown split", str(err.exception))


class ThreeLabelEndToEndTest(unittest.TestCase):
    """m4: three answer words, a partner's own pipeline, contract 0.4.1: score (fake backend, no
    attack), share, then suggest on the home results."""

    def test_score_share_suggest(self):
        words = ["bug", "question", "feature"]
        cases = read_jsonl(FIX / "cases.jsonl")
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp) / "run"
            run_dir.mkdir()
            card = dict(read_json(FIX / "taskcard.json"), contract="0.4.1",
                        answer={"key": "category", "labels": words})
            tc = Path(tmp) / "taskcard.json"
            tc.write_text(json.dumps(card), encoding="utf-8")
            out, quality = [], []
            for i, c in enumerate(cases):
                out.append(outbound_line(c["case_id"], "all_cloud_top", "harmless summary"))
                quality.append({"case_id": c["case_id"], "variant": c.get("variant", 1), "split": "all_local",
                                "repeat": 1, "status": "ok", "units": 1, "correct": 1, "score": 1.0,
                                "passed": True, "confidence": 0.6 + 0.1 * i, "answer": words[i % 3]})
                quality.append({"case_id": c["case_id"], "variant": c.get("variant", 1), "split": "all_cloud_top",
                                "repeat": 1, "status": "ok", "units": 1, "correct": 1, "score": 1.0,
                                "passed": True})
            (run_dir / "outbound.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out), encoding="utf-8")
            (run_dir / "quality.jsonl").write_text("".join(json.dumps(q) + "\n" for q in quality), encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
            env.update(ELFMO_BACKEND="fake", ELFMO_FACTS=str(FIX / "no-facts.json"))
            with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()):
                settings = load_settings(Path(tmp) / "no.env")
                self.assertEqual(score(settings, run_dir, FIX / "candidates.json", no_attack=True,
                                       cases_path=FIX / "cases.jsonl", taskcard_path=tc), 0)
                self.assertEqual(share(run_dir, tc, FIX / "cases.jsonl", FIX / "candidates.json"), 0)
                self.assertEqual(sg.suggest(run_dir, cases=FIX / "cases.jsonl", out=Path(tmp) / "sg"), 0)
            self.assertFalse((run_dir / "calls.jsonl").exists())                     # no model call
            home = [r for r in read_jsonl(run_dir / "results.jsonl") if r["split"] == "all_local"]
            self.assertEqual({r["quality"]["answer"] for r in home}, set(words[:len(home)]))
            shared = read_jsonl(run_dir / "shared" / "results.jsonl")
            self.assertFalse(any("answer" in r["quality"] for r in shared))
            self.assertNotIn("answer", read_json(run_dir / "shared" / "taskcard.json"))
            js = read_json(Path(tmp) / "sg" / "suggest.json")
            pa = [o for o in js["options"] if o["kind"] == "per_answer"]
            self.assertEqual(len(pa), 1)
            self.assertEqual(sorted(pa[0]["labels"]), sorted(words))


class DatasetCheckerTest(unittest.TestCase):
    """M5: the partner checker accepts 0.4.1 and checks the task card's `answer`."""

    def check(self, change):
        with tempfile.TemporaryDirectory() as tmp:
            src = ROOT / "partner-skills" / "examples" / "contact-centre"
            for name in ("cases.jsonl", "candidates.json"):
                (Path(tmp) / name).write_bytes((src / name).read_bytes())
            tc = json.loads((src / "taskcard.json").read_text(encoding="utf-8"))
            change(tc)
            (Path(tmp) / "taskcard.json").write_text(json.dumps(tc), encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", str(CHECKER), tmp], capture_output=True, text=True)
        return p.returncode, p.stdout

    def test_0_4_1_and_a_good_answer_pass(self):
        code, out = self.check(lambda tc: tc.update(contract="0.4.1", answer={"key": "intent",
                                                                               "labels": ["billing", "other"]}))
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT: PASS", out)

    def test_bad_answer_fails(self):
        for bad in ({"key": "intent", "labels": ["one"]}, {"key": "intent", "labels": ["a", "a"]},
                    {"key": "", "labels": ["a", "b"]}, "intent"):
            code, out = self.check(lambda tc: tc.update(contract="0.4.1", answer=bad))
            self.assertNotEqual(code, 0, bad)
            self.assertIn("answer.", out)

    def test_many_labels_warn(self):
        code, out = self.check(lambda tc: tc.update(answer={"key": "k", "labels": [f"w{i}" for i in range(9)]}))
        self.assertEqual(code, 0, out)
        self.assertIn("no local_flags_cloud_confirms option", out)


if __name__ == "__main__":
    unittest.main()
