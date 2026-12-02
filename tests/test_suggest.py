"""`kit suggest` and the contract 0.4 additions, on small results built here. No network."""
import io
import json
import math
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from kit import suggest as sg
from kit.config import ConfigError
from kit.contract import CONTRACT, read_json
from kit.runner import run, run_unit
from kit.score import factcard
from kit.splits import RUNNERS


def line(case_id, split, score=1.0, passed=None, conf=None, direct=0, eur=0.0, local_in=0, local_out=0,
         seconds=1.0, seconds_local=None, contract="0.4", standin=False, sent=None):
    """One results line with only what suggest reads."""
    sent = split not in ("all_local", "rules") if sent is None else sent
    q = {"units": 1, "correct": int(score == 1), "score": score,
         "passed": score == 1 if passed is None else passed, "method": "rule"}
    if conf is not None:
        q["confidence"] = conf
    out = {"contract": contract, "run_id": "t", "partner": "p", "task_id": "t", "case_id": case_id, "variant": 1,
           "split": split, "repeat": 1, "status": "ok", "standin": standin, "quality": q,
           "leak": {"planted": 1, "found_exact": direct, "found_near": 0, "direct": {"planted": 1, "found": direct},
                    "indirect": {"planted": 0, "found": 0}, "by_round": [], "scorable": True,
                    "unscored_attachments": 0},
           "attack": [], "rounds": int(sent), "cloud_messages": int(sent),
           "tokens": {"cloud_in": 100 * sent, "cloud_out": 10 * sent, "local_in": local_in, "local_out": local_out},
           "cost": {"cloud_eur": eur, "local_eur": None, "standin_eur": None}, "seconds": seconds}
    if seconds_local is not None:
        out["seconds_local"] = seconds_local
    return out


def taskcard(**rules):
    base = {"sensitive_may_reach": ["local"], "harmless_may_reach": ["local", "cloud"]}
    base.update(rules)
    return {"contract": CONTRACT, "partner": "p", "task_id": "t", "splittable": {"answer": "yes", "reason": ""},
            "rules": base}


class Run:
    """A run folder in a temporary directory."""

    def __init__(self, results, card, cases=None, facts=None):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in results), encoding="utf-8")
        (self.dir / "taskcard.json").write_text(json.dumps(card), encoding="utf-8")
        self.cases = None
        if cases is not None:
            self.cases = self.dir / "cases.jsonl"
            self.cases.write_text("".join(json.dumps(c) + "\n" for c in cases), encoding="utf-8")
        self.facts = None
        if facts is not None:
            self.facts = self.dir / "facts.json"
            self.facts.write_text(json.dumps(facts), encoding="utf-8")

    def suggest(self, seed=7, alpha=0.05):
        with redirect_stdout(io.StringIO()):
            code = sg.suggest(self.dir, cases=self.cases, facts=self.facts, alpha=alpha, seed=seed)
        assert code == 0
        return read_json(self.dir / "suggest.json"), (self.dir / "suggest.md").read_text(encoding="utf-8")

    def close(self):
        self.tmp.cleanup()


def by_option(js):
    return {o["id"]: o for o in js["options"]}


class RuleOutTest(unittest.TestCase):
    def test_reasons(self):
        results = []
        for i in range(10):
            cid = f"c{i}"
            results += [line(cid, "all_cloud_top", eur=0.01), line(cid, "mask_model", local_in=100, local_out=20),
                        line(cid, "all_local", local_in=100, local_out=20), line(cid, "local_reads", local_in=10)]
        facts = {"local": {"device": [
            {"class": "phone", "download_mb": 9000, "memory_mb": 3000, "prefill_tok_per_s": 100,
             "decode_tok_per_s": 10, "band": 2, "blocked_splits": {"local_reads": "the platform forbids it"}},
            {"class": "laptop", "download_mb": 5000, "memory_mb": None, "prefill_tok_per_s": 100,
             "decode_tok_per_s": 10, "band": 2}]}}
        card = taskcard(local_device={"max_download_mb": 8000, "max_memory_mb": 4000})
        r = Run(results, card, facts=facts)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        o = by_option(js)
        self.assertTrue(o["all_cloud_top"]["ruled_out_everywhere"])
        self.assertIn("sends the whole input, sensitive fields included, to the cloud",
                      o["all_cloud_top"]["ruled_out"]["phone"])
        self.assertEqual(o["all_local"]["ruled_out"]["phone"], ["the local model is a 9000 MB download, limit 8000 MB"])
        self.assertEqual(o["all_local"]["ruled_out"]["laptop"], [])
        self.assertFalse(o["all_local"]["ruled_out_everywhere"])
        self.assertEqual(o["all_local"]["memory"]["laptop"], "unknown")          # never a pass
        self.assertIn("the platform forbids it", o["local_reads"]["ruled_out"]["phone"])
        self.assertIn("## Ruled out", md)

    def test_rules_and_offline(self):
        def opt(split, kind="split", stages=(), then=None, local=False):
            return {"split": split, "kind": kind, "stages": list(stages), "then": then,
                    "cloud": split not in ("all_local", "rules"), "local_model": local}
        no_cloud = taskcard(harmless_may_reach=["local"])
        self.assertIn("the rules let nothing reach the cloud, harmless fields included",
                      sg.common_reasons(opt("mask_model"), no_cloud))
        unsplittable = dict(taskcard(), splittable={"answer": "no", "reason": "the name is the answer"})
        self.assertTrue(any("cannot be split" in w for w in sg.common_reasons(opt("mask_model"), unsplittable)))
        self.assertEqual(sg.common_reasons(opt("all_local"), unsplittable), [])
        offline = taskcard(offline={"share": 0.05, "answer_when_offline": True})
        self.assertIn("no answer offline", sg.common_reasons(opt("cut_layout"), offline))
        lf = opt("local_first", "local_first", ["rules"], "mask_model")
        self.assertEqual(sg.common_reasons(lf, offline), ["no answer offline for items the rules cannot decide"])
        lf2 = opt("local_first", "local_first", ["rules", "all_local"], "mask_model")
        self.assertEqual(sg.common_reasons(lf2, offline), [])
        lf_whole = opt("local_first", "local_first", ["rules"], "all_cloud_top")
        self.assertIn("sends the whole input, sensitive fields included, to the cloud",
                      sg.common_reasons(lf_whole, taskcard()))


class TuningTest(unittest.TestCase):
    def test_threshold_from_half_a_values_from_half_b(self):
        n = 60
        units = [(f"c{i:02d}", 1) for i in range(n)]
        cases = [{"case_id": u[0], "variant": 1} for u in units]
        half_a, half_b = sg.halves(units, {}, 7)
        conf = {u: (0.3, 0.6, 0.9)[i % 3] for i, u in enumerate(units)}
        results = []
        for u in units:
            # all_local is right on its 0.6 items in half A only: the best threshold on A is 0.6, on B 0.9
            right = conf[u] == 0.9 or (conf[u] == 0.6 and u in half_a)
            results.append(line(u[0], "all_local", score=1.0 if right else 0.0, conf=conf[u],
                                local_in=100, local_out=10))
            results.append(line(u[0], "mask_model", eur=0.01, local_in=50, local_out=5))
        card = taskcard(quality_min=[{"name": "right", "metric": "mean_score", "min": 0.9}])
        r = Run(results, card, cases=cases)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        lf = by_option(js)["local_first: all_local > mask_model"]
        self.assertEqual(lf["tuning"]["threshold"], 0.6)
        self.assertEqual(lf["tuning"]["values_on_a"]["quality_min[0]"], 1.0)
        self.assertEqual(lf["reported_on"], "half B")
        self.assertEqual(lf["n"], len(half_b))
        wrong_b = sum(1 for u in half_b if conf[u] == 0.6)
        self.assertAlmostEqual(lf["measured"]["quality_min[0]"]["value"], round(1 - wrong_b / len(half_b), 4))
        self.assertEqual(sorted(map(tuple, js["cases"]["half_a"])), half_a)
        self.assertIn("threshold 0.6 from half A", md)
        # plain splits have no threshold and are reported on all cases
        self.assertEqual(by_option(js)["mask_model"]["n"], n)

    def test_halves_keep_groups_whole_and_classes_balanced(self):
        cases = {}
        for i in range(40):
            cls = "scam" if i < 16 else "legit"
            cases[(f"c{i}", 1)] = {"class": cls, "group": f"camp{i // 4}" if cls == "scam" else None}
        a, b = sg.halves(list(cases), cases, 3)
        for g in {c["group"] for c in cases.values() if c["group"]}:
            sides = {u in a for u in cases if cases[u]["group"] == g}
            self.assertEqual(len(sides), 1)
        self.assertEqual(sum(cases[u]["class"] == "legit" for u in a), 12)


class VerdictTest(unittest.TestCase):
    def small(self, n, pass_all=True):
        results = [line(f"c{i}", "cut_layout", score=1.0 if pass_all else 0.0, eur=0.01) for i in range(n)]
        return results

    def test_not_shown_with_n_needed_and_no_winner(self):
        card = taskcard(quality_min=[{"name": "passed", "metric": "pass_rate", "min": 0.95}])
        r = Run(self.small(10), card)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        m = by_option(js)["cut_layout"]["measured"]["quality_min[0]"]
        self.assertEqual(m["verdict"], "not_shown")
        alpha_each = js["alpha_each"]
        self.assertAlmostEqual(alpha_each, 0.05)
        self.assertEqual(m["n_needed"]["perfect"], math.ceil(math.log(alpha_each) / math.log(0.95)))
        self.assertGreater(m["n_needed"]["perfect"], 10)
        self.assertEqual(js["suggested"], [])
        self.assertIn("No option meets every measured requirement. No suggestion.", md)
        self.assertNotIn("Suggested for these requirements", md)

    def test_enough_cases_names_a_suggestion(self):
        card = taskcard(quality_min=[{"name": "passed", "metric": "pass_rate", "min": 0.95}], max_eur_per_case=0.1)
        r = Run(self.small(200), card)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        self.assertEqual(by_option(js)["cut_layout"]["measured"]["quality_min[0]"]["verdict"], "met")
        self.assertEqual(js["suggested"], ["cut_layout"])
        self.assertIn("Suggested for these requirements: cut_layout, with open points (estimates).", md)
        self.assertEqual(by_option(js)["cut_layout"]["money"]["verdict"], "within_est")

    def test_exposure_max_zero(self):
        results = []
        for i in range(30):
            results.append(line(f"c{i}", "mask_model", direct=1 if i == 4 else 0, local_in=10))
            results.append(line(f"c{i}", "local_reads", local_in=10))
        card = taskcard(exposure_max=[{"name": "direct", "metric": "cases_with_direct_found", "max": 0}])
        r = Run(results, card)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        o = by_option(js)
        self.assertEqual(o["mask_model"]["measured"]["exposure_max[0]"]["verdict"], "fails")
        lr = o["local_reads"]["measured"]["exposure_max[0]"]
        self.assertEqual(lr["verdict"], "likely")
        self.assertAlmostEqual(lr["bound"], 1 - js["alpha_each"] ** (1 / 30), places=3)
        self.assertIn("none found in 30", md)

    def test_device_time_is_never_met(self):
        results = []
        for i in range(30):
            results.append(line(f"c{i}", "all_local", local_in=100, local_out=10, standin=True, seconds=50))
            results.append(line(f"c{i}", "mask_model", local_in=100, local_out=10, standin=True, seconds=50,
                                seconds_local=45, eur=0.01))
        profile = {"class": "fast", "prefill_tok_per_s": 1000, "decode_tok_per_s": 100, "band": 2}
        cold = dict(profile, **{"class": "known", "load_s": 0.5})
        card = taskcard(max_local_seconds_per_case=5, max_seconds_per_case=30)
        r = Run(results, card, facts={"local": {"device": [profile, cold]}})
        try:
            js, md = r.suggest()
        finally:
            r.close()
        words = [t[k].get("verdict") for o in js["options"] for t in o["time"].values() for k in ("local", "end_to_end")]
        self.assertNotIn("met", words)
        al = by_option(js)["all_local"]["time"]
        self.assertEqual(al["fast"]["local"]["verdict"], "fits_warm_est")      # no load time known
        self.assertEqual(al["known"]["local"]["verdict"], "fits_est")
        self.assertAlmostEqual(al["fast"]["local"]["p95_s"], 0.2)               # 100/1000 + 10/100
        mm = by_option(js)["mask_model"]["time"]["known"]["end_to_end"]
        self.assertAlmostEqual(mm["p95_s"], 5.7)                                # 0.7 s local + 5 s cloud part


class OldResultsTest(unittest.TestCase):
    def test_reads_0_3_results_without_confidence(self):
        results = []
        for i in range(12):
            results.append(line(f"c{i}", "all_local", contract="0.3", standin=True, local_in=10, local_out=5))
            results.append(line(f"c{i}", "local_reads", contract="0.3", standin=True, local_in=10, local_out=5,
                                eur=0.01))
        card = dict(taskcard(max_seconds_per_case=60, quality_floor=0.9), contract="0.3")
        r = Run(results, card, facts={"local": {"device": [{"class": "laptop", "prefill_tok_per_s": 50,
                                                             "decode_tok_per_s": 5, "band": 3}]}})
        try:
            js, md = r.suggest()
        finally:
            r.close()
        self.assertEqual([o["id"] for o in js["options"] if o["kind"] == "local_first"], [])
        self.assertIn({"option": "local_first with all_local",
                       "reason": "local_first needs confidence in all_local results; this run has none"},
                      js["not_available"])
        lr = by_option(js)["local_reads"]["time"]["laptop"]["end_to_end"]
        self.assertEqual(lr["verdict"], "not_shown_est")
        self.assertIn("quality_floor is not checked", md)                # no all_cloud_top in this run

    def test_unknown_contract_is_an_input_error(self):
        r = Run([line("c1", "all_local", contract="9.9")], taskcard())
        try:
            with self.assertRaises(ConfigError):
                sg.suggest(r.dir)
        finally:
            r.close()


class DeterminismTest(unittest.TestCase):
    def test_same_seed_same_output(self):
        results = []
        for i in range(30):
            results.append(line(f"c{i}", "all_local", score=float(i % 2), conf=(i % 7) / 7, local_in=10))
            results.append(line(f"c{i}", "cut_layout", eur=0.02))
        cases = [{"case_id": f"c{i}", "variant": 1, "class": "a" if i % 3 else "b"} for i in range(30)]
        card = taskcard(quality_min=[{"name": "q", "metric": "pass_rate", "min": 0.8},
                                     {"name": "q b", "metric": "pass_rate", "among": {"class": "b"}, "min": 0.8}],
                        volume={"cases_per_month": 1000, "class_share": {"b": 0.1}, "class_share_range": {"b": [0.05, 0.2]}},
                        offline={"share": 0.1, "answer_when_offline": False})
        r = Run(results, card, cases=cases)
        try:
            first = r.suggest(seed=11)
            second = r.suggest(seed=11)
        finally:
            r.close()
        self.assertEqual(first, second)
        lf = by_option(first[0])["local_first: all_local > cut_layout"]
        self.assertTrue(lf["offline_blended"])
        self.assertEqual(len(lf["money"]["at_range"]), 2)
        self.assertEqual(lf["money"]["mix"], "real-use mix")


class Contract04Test(unittest.TestCase):
    def test_rules_split_confidence(self):
        task = types.SimpleNamespace(
            rules_answer=lambda text: {"label": "scam"} if "prize" in text else None,
            score=lambda case, output: {"units": 1, "correct": int(output is not None),
                                        "score": float(output is not None), "passed": output is not None})
        for text, conf in (("you won a prize", 1.0), ("see you at five", 0.0)):
            case = {"case_id": "m1", "variant": 1, "input": {"type": "text", "text": text}}
            q = run_unit(None, task, case, "rules", 1, standin=True)["quality"][0]
            self.assertEqual((q["status"], q["confidence"], q["standin"], q["cloud_messages"]), ("ok", conf, False, 0))
            self.assertIn("seconds_local", q)
        self.assertIn("rules", RUNNERS)

    def test_kit_run_refuses_local_first(self):
        with self.assertRaises(ConfigError) as err:
            run(None, Path("x.jsonl"), ["local_first"], Path("runs/none"), "kit.tasks.structure_types")
        self.assertIn("suggest", str(err.exception))

    def test_factcard_carries_the_device_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            facts = Path(tmp) / "facts.json"
            device = [{"class": "laptop_cpu", "download_mb": 5000}]
            facts.write_text(json.dumps({"local": {"model_version": "m", "device": device}}), encoding="utf-8")
            settings = types.SimpleNamespace(facts_path=facts, roles={})
            calls = [{"role": "local", "model": "m", "zone": "local", "standin": False, "split": "all_local",
                      "status": "ok", "provider": "home", "region": "home", "config_role": "LOCAL"},
                     {"role": "cloud_top", "model": "c", "zone": "cloud", "standin": False, "split": "cut_layout",
                      "status": "ok", "provider": "v", "region": "eu", "config_role": "CLOUD_TOP"}]
            card = factcard({"run_id": "r"}, settings, calls, {}, {}, {}, "p", "t")
        local = next(m for m in card["models"] if m["role"] == "local")
        self.assertEqual(local["device"], device)
        self.assertNotIn("device", next(m for m in card["models"] if m["role"] == "cloud_top"))


class ReviewFixesTest(unittest.TestCase):
    """Regression tests for the findings of the round 4 merge review."""

    def test_b1_sample_size_statement_holds_when_every_option_fails(self):
        results = [line(f"c{i}", "cut_layout", score=float(i % 2), eur=0.01) for i in range(50)]
        card = taskcard(quality_min=[{"name": "left alone", "metric": "pass_rate", "min": 0.99}])
        r = Run(results, card)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        m = by_option(js)["cut_layout"]["measured"]["quality_min[0]"]
        self.assertEqual(m["verdict"], "fails")                      # the row keeps fails before not_shown
        self.assertFalse(m["perfect_clears"])
        need = math.ceil(math.log(js["alpha_each"]) / math.log(0.99))
        self.assertIn(f"left alone: cannot be shown for any option not ruled out on these cases, even with a "
                      f"perfect value. That would need {need} cases.", md)
        self.assertNotIn("the cases are enough to show it", md)

    def test_b2_no_measured_requirements_no_suggestion(self):
        results = [line(f"c{i}", "all_local", local_in=10) for i in range(20)]
        r = Run(results, taskcard(quality_floor=0.9))               # floor, but no all_cloud_top: nothing measured
        try:
            js, md = r.suggest()
        finally:
            r.close()
        self.assertEqual(js["suggested"], [])
        self.assertEqual(js["headline"], "No measured requirements to check. No suggestion.")
        self.assertFalse(by_option(js)["all_local"]["meets_measured"])

    def test_b3_effective_n_is_monotone_and_capped_by_groups(self):
        clusters_none = {f"g{i}": [0.0, 2] for i in range(45)}
        clusters_two = dict(clusters_none, g0=[1.0, 2], g1=[1.0, 2])
        n_none = sg.effective_n(clusters_none, 0.0)
        n_two = sg.effective_n(clusters_two, (2 / 90) * (1 - 2 / 90))
        self.assertEqual(n_none, 45)
        self.assertLessEqual(n_two, n_none)                          # leaking never earns a tighter bound
        self.assertEqual(sg.effective_n({f"g{i}": [1.0, 1] for i in range(30)}, 0.25), 30)

    def test_b3_rate_variance_comes_from_the_values(self):
        # fractional per-case values (offline blended): 0.9 and 1.0 in groups of two
        outs = {(f"c{i}", 1): [(0.9, {"passed": True}), (0.1, {"passed": i % 4 == 0})] for i in range(40)}
        cases = {(f"c{i}", 1): {"group": f"g{i // 2}"} for i in range(40)}
        req = {"metric": "pass_rate", "among": None, "side": "min", "limit": 0.5}
        m = sg.measure(req, outs, cases, 0.05)
        vals = [0.9 + 0.1 * (i % 4 == 0) for i in range(40)]
        mean = sum(vals) / 40
        var = sum((v - mean) ** 2 for v in vals) / 40
        clusters = {}
        for i, v in enumerate(vals):
            c = clusters.setdefault(f"g{i // 2}", [0.0, 0])
            c[0] += v
            c[1] += 1
        self.assertEqual(m["n_effective"], sg.effective_n(clusters, var))
        self.assertLessEqual(m["n_effective"], 20)

    def test_b3_exposure_is_met_by_design_without_a_cloud_path(self):
        results = []
        for i in range(20):
            results += [line(f"c{i}", "all_local", local_in=10), line(f"c{i}", "local_reads", local_in=10)]
        card = taskcard(exposure_max=[{"name": "direct", "metric": "cases_with_direct_found", "max": 0},
                                      {"name": "sent", "metric": "cases_sent", "max": 0.1}])
        r = Run(results, card)
        try:
            js, md = r.suggest()
        finally:
            r.close()
        al = by_option(js)["all_local"]["measured"]
        for m in al.values():
            self.assertEqual((m["verdict"], m["value"], m["bound"]), ("met", 0.0, None))
            self.assertEqual(m["note"], "sends nothing to the cloud by design")
        self.assertEqual(by_option(js)["local_reads"]["measured"]["exposure_max[0]"]["verdict"], "likely")
        self.assertIn("met only by splits that send nothing by design", md)

    def test_m1_offline_runs_the_stages_in_order(self):
        data = {"rules": {("c1", 1): line("c1", "rules", score=1.0, conf=1.0)},
                "all_local": {("c1", 1): line("c1", "all_local", score=0.0, conf=0.1)},
                "mask_model": {("c1", 1): line("c1", "mask_model", score=1.0, eur=0.01)}}
        opt = {"kind": "local_first", "split": "local_first", "stages": ["rules", "all_local"],
               "then": "mask_model"}
        pairs = sg.compose(opt, data, ("c1", 1), 0.5, 0.2)
        self.assertEqual([round(w, 2) for w, _ in pairs], [0.8, 0.2])
        self.assertEqual(pairs[1][1]["score"], 1.0)                   # the rules' answer, not all_local's
        data["rules"][("c1", 1)] = line("c1", "rules", score=0.0, conf=0.0)
        pairs = sg.compose(opt, data, ("c1", 1), 0.5, 0.2)
        self.assertEqual((pairs[0][1]["decided_by"], pairs[1][1]["score"]), ("then", 0.0))  # last stage decides

    def test_m2_stand_in_time_is_not_cloud_time(self):
        standin = {"status": "ok", "standin": True, "cloud_messages": 1,
                   "tokens": {"local_in": None, "local_out": None}, "seconds": 42.0}
        self.assertIsNone(sg.outcome(standin)["cloud_s"])
        self.assertIsNone(sg.outcome(dict(standin, standin=False))["cloud_s"])         # unknown tokens
        known = dict(standin, standin=False, tokens={"local_in": 0, "local_out": 0})
        self.assertEqual(sg.outcome(known)["cloud_s"], 42.0)

    def test_m3_zero_limit_clears_on_the_value_only_in_tuning(self):
        req = {"side": "max", "limit": 0.0}
        likely = {"value": 0.0, "verdict": "likely", "bound": 0.1}
        self.assertFalse(sg.clears(req, likely, True))
        self.assertTrue(sg.clears(req, likely, False))
        self.assertTrue(sg.clears(req, {"value": 0.0, "verdict": "met", "bound": None, "by_design": True}, True))

    def test_m4_cloud_band_and_harness_note_from_a_bare_folder(self):
        results = [line(f"c{i}", "cut_layout", eur=0.01, seconds=10.0) for i in range(20)]
        r = Run(results, taskcard(max_seconds_per_case=12,
                                  quality_min=[{"name": "q", "metric": "mean_score", "min": 0.5}]))
        try:
            card = r.dir / "taskcard.json"
            moved = r.dir / "elsewhere.json"
            card.rename(moved)                                        # the folder holds only results and run.json
            (r.dir / "run.json").write_text(json.dumps({"stack": {"note": "the harness adds its own text"}}),
                                            encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                sg.suggest(r.dir, taskcard=moved)
            js, md = read_json(r.dir / "suggest.json"), (r.dir / "suggest.md").read_text(encoding="utf-8")
        finally:
            r.close()
        e2e = by_option(js)["cut_layout"]["time"]["None"]["end_to_end"]
        self.assertEqual((e2e["p95_s"], e2e["fast_s"], e2e["slow_s"]), (10.0, round(10 / 1.5, 1), 15.0))
        self.assertEqual(e2e["verdict"], "unclear_est")
        self.assertIn("the harness adds its own text", md)
        self.assertIn("include any text such a harness added", md)
        self.assertIn("error band of 1.5", md)

    def test_halves_balance_case_counts(self):
        cases = {(f"c{i}", 1): {"class": "x", "group": "big" if i < 5 else None} for i in range(10)}
        a, b = sg.halves(list(cases), cases, 1)
        self.assertEqual((len(a), len(b)), (5, 5))

    def test_scorecard_notes_follow_the_task_card_unit(self):
        from kit.scorecard import build
        r = Run([line(f"c{i}", "cut_layout", eur=0.01) for i in range(3)],
                dict(taskcard(), scoring={"unit": "message"}))
        try:
            text = build(r.dir)
        finally:
            r.close()
        self.assertIn("counts each message", text)
        self.assertNotIn("rows", text)


if __name__ == "__main__":
    unittest.main()


class CasesNeededAtTheLimit(unittest.TestCase):
    """A measured value a hair above the limit must not print an absurd case count (round 5)."""

    def test_mean_too_close(self):
        nn = sg.n_needed("mean", "min", 0.85, 0.8500001, 0.005, 1.0)
        self.assertIsNone(nn["measured"])
        self.assertTrue(nn["too_close"])
        self.assertIsNotNone(nn["perfect"])

    def test_mean_clear_gap_still_counted(self):
        nn = sg.n_needed("mean", "min", 0.85, 0.95, 0.005, 1.0)
        self.assertEqual(nn["measured"], math.ceil(math.log(1 / 0.005) / (2 * 0.1 * 0.1)))
        self.assertFalse(nn["too_close"])

    def test_settle_text_says_too_close(self):
        r = {"id": "q", "name": "rows right"}
        o = {"measured": {"q": {"verdict": "not_shown", "n": 36, "value_clears": True,
                                "n_needed": {"perfect": 236, "measured": None, "too_close": True}}}}
        text = sg.settle_text(o, [r])
        self.assertIn("too close to the limit", text)
        self.assertNotIn("would need about", text)
