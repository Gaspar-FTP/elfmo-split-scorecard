"""A threshold per answer (local_flags_cloud_confirms, contract 0.4.1): routing, tuning on half A,
the menu, the answer word in the results, and a generic three-label task. No network."""
import math
import types
import unittest

from kit import suggest as sg
from kit.config import ConfigError
from kit.contract import PER_ANSWER, answer_spec
from kit.score import answer_word, results_line

from test_suggest import Run, by_option, line, taskcard

NEVER = sg.NEVER
SCAM = {"key": "label", "labels": ["scam", "legit"]}


def local(case_id, answer, conf, score=1.0, status="ok", local_in=100, local_out=10, eur=0.0):
    out = line(case_id, "all_local", score=score, conf=conf, local_in=local_in, local_out=local_out, eur=eur)
    if answer is not None:
        out["quality"]["answer"] = answer
    out["status"] = status
    return out


def opt(then="all_cloud_top", labels=("scam", "legit")):
    return {"kind": "per_answer", "split": PER_ANSWER, "stages": ["all_local"], "then": then,
            "labels": list(labels), "cloud": True, "local_model": True}


class RoutingTest(unittest.TestCase):
    """Which items stay, which go up, and what is added up."""

    def setUp(self):
        self.data = {"all_local": {}, "all_cloud_top": {}}
        rows = {"u_scam_sure": ("scam", 0.99, 0.0), "u_legit_sure": ("legit", 0.9, 1.0),
                "u_legit_unsure": ("legit", 0.5, 0.0), "u_legit_noconf": ("legit", None, 1.0),
                "u_other_word": ("spam", 0.99, 0.0), "u_failed": (None, None, 0.0)}
        for cid, (answer, conf, score) in rows.items():
            self.data["all_local"][(cid, 1)] = local(cid, answer, conf, score=score, eur=0.0001,
                                                     status="failed" if cid == "u_failed" else "ok")
            self.data["all_cloud_top"][(cid, 1)] = line(cid, "all_cloud_top", score=1.0, eur=0.005, direct=1,
                                                        seconds=3.0)
        self.thresholds = {"scam": NEVER, "legit": 0.8}

    def online(self, cid, thresholds=None):
        pairs = sg.compose(opt(), self.data, (cid, 1), thresholds or self.thresholds, 0.0)
        self.assertEqual(len(pairs), 1)
        return pairs[0][1]

    def test_scam_goes_up_with_costs_and_exposure_added(self):
        o = self.online("u_scam_sure")
        self.assertEqual(o["decided_by"], "then")
        self.assertEqual(o["local_answer"], "scam")
        self.assertEqual(o["score"], 1.0)                           # the cloud's answer stands
        self.assertTrue(o["sent"] and o["direct"])                  # exposure of the cloud split
        self.assertAlmostEqual(o["eur"], 0.0051)                    # local + cloud
        self.assertEqual((o["local_in"], o["local_out"]), (100, 10))  # the local work that ran first
        self.assertEqual(o["cloud_s"], 3.0)

    def test_confident_legit_stays_with_nothing_sent(self):
        o = self.online("u_legit_sure")
        self.assertEqual(o["decided_by"], "all_local")
        self.assertEqual((o["sent"], o["direct"], o["any"], o["cloud_s"]), (False, False, False, 0.0))
        self.assertAlmostEqual(o["eur"], 0.0001)
        self.assertEqual(o["score"], 1.0)

    def test_unsure_missing_confidence_unknown_word_and_failed_go_up(self):
        for cid in ("u_legit_unsure", "u_legit_noconf", "u_other_word", "u_failed"):
            self.assertEqual(self.online(cid)["decided_by"], "then", cid)
        # a missing confidence counts as 0: it stays only where the word always stays
        self.assertEqual(self.online("u_legit_noconf", {"scam": NEVER, "legit": 0.0})["decided_by"], "all_local")

    def test_offline_keeps_the_local_answer_whatever_its_confidence(self):
        pairs = sg.compose(opt(), self.data, ("u_scam_sure", 1), self.thresholds, 0.05)
        self.assertEqual([round(w, 2) for w, _ in pairs], [0.95, 0.05])
        off = pairs[1][1]
        self.assertEqual((off["decided_by"], off["score"], off["sent"]), ("offline", 0.0, False))
        pairs = sg.compose(opt(), self.data, ("u_legit_unsure", 1), self.thresholds, 0.05)
        self.assertEqual(pairs[0][1]["decided_by"], "then")
        self.assertEqual(pairs[1][1]["decided_by"], "offline")       # low confidence, but no connection

    def test_stays_local_rule(self):
        self.assertTrue(sg.stays_local("legit", 0.8, {"legit": 0.8}))
        self.assertFalse(sg.stays_local("legit", 0.79, {"legit": 0.8}))
        self.assertFalse(sg.stays_local("scam", 1.0, {"scam": NEVER}))
        self.assertFalse(sg.stays_local(None, 1.0, {"scam": 0.0}))


def scam_run(n=80, seed_flip=False):
    """n messages, half scams. all_local calls every scam a scam, and calls legitimate messages scams
    half the time, with its highest confidence (0.99); its legit answers are right. So no confidence
    threshold separates its wrong scam answers from its right ones. The cloud is always right."""
    results, cases = [], []
    for i in range(n):
        cid = f"m{i:03d}"
        cls = "scam" if i % 2 else "legit"
        cases.append({"case_id": cid, "variant": 1, "class": cls})
        if cls == "scam":
            answer, right = "scam", True
        else:
            answer = "scam" if i % 4 == 0 else "legit"
            right = answer == "legit"
        conf = 0.9 + 0.01 * (i % 5) if right else 0.99
        results.append(local(cid, answer, conf, score=1.0 if right else 0.0))
        results.append(line(cid, "all_cloud_top", score=1.0, eur=0.005))
    return results, cases


class TuningTest(unittest.TestCase):
    def card(self, **rules):
        return dict(taskcard(sensitive_may_reach=["local", "cloud"], **rules), answer=SCAM)

    def test_thresholds_come_from_half_a_only(self):
        results, cases = scam_run()
        card = self.card(quality_min=[{"name": "legit", "metric": "pass_rate", "among": {"class": "legit"},
                                       "min": 0.9}])
        r = Run(results, card, cases=cases)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        pa = by_option(js)[f"{PER_ANSWER}: all_local > all_cloud_top"]
        self.assertEqual(pa["tuning"]["thresholds"]["scam"], NEVER)    # scam verdicts go up to be confirmed
        self.assertEqual(pa["tuning"]["thresholds"]["legit"], 0.0)     # legit verdicts stay
        self.assertEqual(pa["reported_on"], "half B")
        self.assertEqual(pa["routing"]["per_answer"]["legit"]["decided_locally"], 1.0)
        self.assertEqual(pa["routing"]["per_answer"]["scam"]["decided_locally"], 0.0)
        self.assertIn("scam: always up; legit: always stays", md)

        # change every half-B outcome: the thresholds and the grid must not move
        half_b = {tuple(u) for u in js["cases"]["half_b"]}
        changed = []
        for x in results:
            x = dict(x, quality=dict(x["quality"]))
            if (x["case_id"], 1) in half_b:
                x["quality"].update(score=1.0 - x["quality"]["score"], passed=not x["quality"]["passed"])
                if x["split"] == "all_local":
                    x["quality"].update(confidence=0.31, answer="legit")
            changed.append(x)
        r2 = Run(changed, card, cases=cases)
        try:
            js2, _ = r2.suggest()
        finally:
            r2.close()
        pa2 = by_option(js2)[f"{PER_ANSWER}: all_local > all_cloud_top"]
        self.assertEqual(js2["cases"], js["cases"])
        for key in ("thresholds", "grid_values", "values_on_a", "how"):
            self.assertEqual(pa2["tuning"][key], pa["tuning"][key], key)
        self.assertNotEqual(pa2["measured"], pa["measured"])         # half B did change

    def test_not_shown_with_cases_needed(self):
        results, cases = scam_run(n=40)
        card = self.card(quality_min=[{"name": "legit", "metric": "pass_rate", "among": {"class": "legit"},
                                       "min": 0.99}])
        r = Run(results, card, cases=cases)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        m = by_option(js)[f"{PER_ANSWER}: all_local > all_cloud_top"]["measured"]["quality_min[0]"]
        self.assertEqual(m["verdict"], "not_shown")
        self.assertEqual(m["n_needed"]["perfect"], math.ceil(math.log(js["alpha_each"]) / math.log(0.99)))
        self.assertEqual(js["suggested"], [])
        self.assertIn(f"{PER_ANSWER}: all_local > all_cloud_top: legit: not shown on {m['n']} cases", md)

    def test_composed_option_counts_once_in_the_error_budget(self):
        results, cases = scam_run()
        card = self.card(quality_min=[{"name": "q", "metric": "pass_rate", "min": 0.5}])
        r = Run(results, card, cases=cases)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        # all_cloud_top, all_local, local_first and the per-answer option: 4 options x 1 requirement
        self.assertEqual(js["options_not_ruled_out"], 4)
        self.assertAlmostEqual(js["alpha_each"], 0.05 / 4)
        self.assertIn("the grid size does not enter them", md)


class MenuTest(unittest.TestCase):
    def test_not_available_without_answer_labels_in_the_task_card(self):
        results, cases = scam_run(n=20)
        r = Run(results, taskcard(), cases=cases)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        self.assertFalse([o for o in js["options"] if o["kind"] == "per_answer"])
        reason = next(x["reason"] for x in js["not_available"] if x["option"] == PER_ANSWER)
        self.assertIn("declares no answer labels", reason)
        self.assertIn(f"- {PER_ANSWER}: the task card declares no answer labels", md)

    def test_not_available_when_results_lack_the_answer_word(self):
        results, cases = scam_run(n=20)
        for x in results:
            x["quality"].pop("answer", None)
        r = Run(results, dict(taskcard(), answer=SCAM), cases=cases)
        try:
            js, _ = r.suggest()
        finally:
            r.close()
        self.assertFalse([o for o in js["options"] if o["kind"] == "per_answer"])
        reason = next(x["reason"] for x in js["not_available"] if x["option"] == PER_ANSWER)
        self.assertIn("quality.answer", reason)

    def test_not_available_without_confidence_or_cloud(self):
        results, _ = scam_run(n=20)
        for x in results:
            x["quality"].pop("confidence", None)
        opts, missing = sg.per_answer_menu(sg_data(results), ("label", ["scam", "legit"]), ["all_cloud_top"])
        self.assertEqual(opts, [])
        self.assertIn("confidence", missing[0]["reason"])
        results, _ = scam_run(n=20)
        opts, missing = sg.per_answer_menu(sg_data(results), ("label", ["scam", "legit"]), [])
        self.assertIn("nowhere to go up", missing[0]["reason"])


def sg_data(results):
    data = {}
    for x in results:
        data.setdefault(x["split"], {})[(x["case_id"], 1)] = x
    return data


class ThreeLabelTest(unittest.TestCase):
    """A ticket-triage task with three answer words: nothing about scams."""

    LABELS = ["bug", "question", "feature"]

    def test_grid_is_capped_and_thresholds_are_per_word(self):
        results, cases = [], []
        for i in range(150):
            cid = f"t{i:03d}"
            word = self.LABELS[i % 3]
            cases.append({"case_id": cid, "variant": 1, "class": word})
            conf = round(0.5 + 0.05 * (i % 10), 2)                    # ten different confidences per word
            right = word != "bug"                                     # the local model is wrong on every "bug"
            results.append(local(cid, word, conf, score=1.0 if right else 0.0))
            results.append(line(cid, "cut_layout", score=1.0, eur=0.01))
        card = dict(taskcard(quality_min=[{"name": "right", "metric": "pass_rate", "min": 0.9}]),
                    answer={"key": "category", "labels": self.LABELS})
        r = Run(results, card, cases=cases)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        pa = by_option(js)[f"{PER_ANSWER}: all_local > cut_layout"]
        t = pa["tuning"]
        self.assertLessEqual(t["grid_size"], sg.COMBOS_MAX)
        self.assertEqual(t["grid_size"], math.prod(len(v) for v in t["grid_values"].values()))
        for word, values in t["grid_values"].items():
            self.assertLessEqual(len(values), sg.PER_LABEL_MAX)
            self.assertEqual((values[0], values[-1]), (0.0, NEVER))
        self.assertEqual(t["thresholds"], {"bug": NEVER, "question": 0.0, "feature": 0.0})
        self.assertEqual(t["how"], "every bound clears on half A")
        routing = pa["routing"]["per_answer"]
        self.assertEqual((routing["bug"]["decided_locally"], routing["question"]["decided_locally"]), (0.0, 1.0))
        self.assertEqual(pa["measured"]["quality_min[0]"]["value"], 1.0)
        self.assertIn("`bug` 0.0% of", md)

    def test_more_words_fewer_values_each(self):
        data = {"all_local": {}}
        words = ["a", "b", "c", "d"]
        for i in range(200):
            data["all_local"][(f"c{i}", 1)] = local(f"c{i}", words[i % 4], round(0.3 + 0.01 * (i % 60), 2))
        per, combos = sg.answer_grid(data, sorted(data["all_local"]), words)
        self.assertLessEqual(len(combos), sg.COMBOS_MAX)
        self.assertEqual({len(v) for v in per.values()}, {4})                   # 4 ** 4 = 256
        again = sg.answer_grid(data, sorted(data["all_local"]), words)
        self.assertEqual((per, combos), again)                                   # deterministic


class AnswerWordTest(unittest.TestCase):
    def test_answer_spec(self):
        self.assertIsNone(answer_spec({}))
        self.assertEqual(answer_spec({"answer": SCAM}), ("label", ["scam", "legit"]))
        for bad in ({"key": "label"}, {"key": "", "labels": ["a", "b"]}, {"key": "k", "labels": ["a"]},
                    {"key": "k", "labels": ["a", "a"]}, "label"):
            with self.assertRaises(ConfigError):
                answer_spec({"answer": bad})

    def test_score_writes_the_answer_word_home_only(self):
        spec = ("label", ["scam", "legit"])
        ok = {"status": "ok", "output": {"label": "scam", "confidence": 0.9}}
        self.assertEqual(answer_word(ok, spec), "scam")
        self.assertIsNone(answer_word(ok, None))                                   # no task card `answer`
        self.assertIsNone(answer_word({"status": "ok", "output": {"label": "spam"}}, spec))
        self.assertIsNone(answer_word({"status": "failed", "output": {"label": "scam"}}, spec))
        self.assertIsNone(answer_word({"status": "ok", "output": None}, spec))     # rules with no answer
        self.assertEqual(answer_word({"status": "ok", "answer": "legit"}, spec), "legit")  # own pipeline

        settings = types.SimpleNamespace(role=lambda name: types.SimpleNamespace(standin=False))
        q = {"case_id": "m1", "variant": 1, "split": "all_local", "repeat": 1, "status": "ok", "units": 1,
             "correct": 1, "score": 1.0, "passed": True, "confidence": 0.9, "output": {"label": "scam"},
             "tokens": {}, "cost_usd": {}, "seconds": 1.0}
        args = ({"run_id": "r"}, settings, {"case_id": "m1"}, q, [], [], [], 1.0, "p", "t")
        self.assertEqual(results_line(*args, answer=spec)["quality"]["answer"], "scam")
        self.assertNotIn("answer", results_line(*args)["quality"])


if __name__ == "__main__":
    unittest.main()
