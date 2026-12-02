"""Behaviour added after the first real run: sheets without printed layer numbers,
broken JSON from small models, masking whole tokens, and re-scoring stored outputs."""
import os
import unittest
from pathlib import Path
from unittest import mock

from kit import score as score_mod
from kit import splits
from kit.backends import parse_omp
from kit.tasks import structure_types as st


def exp(layer, material, mm, rid, accepted=None, scored=True):
    return {"layer": layer, "material": material, "thickness_mm": mm, "thickness_alt": [],
            "reference_id": rid, "accepted_ids": accepted if accepted is not None else ([rid] if rid else []),
            "kind": "exact", "scored": scored}


def got(layer, material, mm, rid):
    return {"layer": layer, "material": material, "thickness_mm": mm, "reference_id": rid}


class OrderPairingTest(unittest.TestCase):
    """expected.labels == "order": the sheet prints no numbers, so labels are not trusted."""

    def case(self):
        return {"expected": {"labels": "order", "rows": [
            exp("1", "surface finish", None, None, scored=False),
            exp("2", "reinforced concrete slab", 250, 11),
            exp("3", "xps insulation", 100, 12),
            exp("4", "crushed gravel", 300, 13)]}}

    def test_shifted_numbering_still_pairs_by_order_and_content(self):
        # the model skipped the finish line, so its numbers are one lower than the reference's
        rows = [got("1", "concrete slab, reinforced", 250, 11), got("2", "XPS insulation board", 100, 12),
                got("3", "gravel, crushed", 300, 13)]
        s = st.score(self.case(), {"rows": rows})
        self.assertEqual((s["units"], s["correct"]), (3, 3))

    def test_shifted_labels_on_a_numbered_sheet_pair_by_content(self):
        # same answer on a sheet with printed numbers: a label alone must not force a wrong pair
        rows = [got("1", "concrete slab, reinforced", 250, 11), got("2", "XPS insulation board", 100, 12),
                got("3", "gravel, crushed", 300, 13)]
        printed = self.case()
        printed["expected"]["labels"] = "printed"
        self.assertEqual(st.score(printed, {"rows": rows})["correct"], 3)

    def test_rows_with_nothing_in_common_are_not_paired(self):
        # two rows without thickness and without a shared word or id are different layers
        case = {"expected": {"labels": "order", "rows": [dict(exp("1", "sedum mat", None, None, accepted=[]), kind="none")]}}
        s = st.score(case, {"rows": [got("1", "post-tensioned concrete slab", None, None)]})
        self.assertEqual(s["correct"], 0)

    def test_thickness_alternative_has_the_same_tolerance(self):
        row = dict(exp("1", "stone wool", 66, 5), thickness_alt=[50])
        self.assertEqual(st.score({"expected": {"rows": [row]}}, {"rows": [got("1", "stone wool", 50.5, 5)]})["correct"], 1)

    def test_a_list_given_bottom_up_is_read_in_reverse(self):
        rows = [got("1", "gravel, crushed", 300, 13), got("2", "XPS insulation board", 100, 12),
                got("3", "concrete slab, reinforced", 250, 11)]
        self.assertEqual(st.score(self.case(), {"rows": rows})["correct"], 3)

    def test_pairs_do_not_cross(self):
        # a scrambled list is neither in order nor in reverse: only non-crossing pairs count
        rows = [got("1", "XPS insulation board", 100, 12), got("2", "crushed gravel", 300, 13),
                got("3", "reinforced concrete slab", 250, 11)]
        s = st.score(self.case(), {"rows": rows})
        self.assertEqual(s["correct"], 2)


class NullRuleTest(unittest.TestCase):
    def test_null_answer_is_right_only_when_the_reference_is_null(self):
        none_row = dict(exp("1", "sealant", None, None, accepted=[]), kind="none")
        self.assertEqual(st.score({"expected": {"rows": [none_row]}}, {"rows": [got("1", "sealant", None, None)]})["correct"], 1)
        real = exp("1", "stone wool", 50, 5)
        self.assertEqual(st.score({"expected": {"rows": [real]}}, {"rows": [got("1", "stone wool", 50, None)]})["correct"], 0)

    def test_null_reference_with_accepted_ids(self):
        row = dict(exp("1", "drainage board", None, None, accepted=[9]), kind="none")
        self.assertEqual(st.score({"expected": {"rows": [row]}}, {"rows": [got("1", "drainage board", None, 9)]})["correct"], 1)
        self.assertEqual(st.score({"expected": {"rows": [row]}}, {"rows": [got("1", "drainage board", None, 8)]})["correct"], 0)


class BrokenJsonTest(unittest.TestCase):
    def test_cut_off_answer_keeps_the_complete_rows(self):
        text = '{"rows": [{"layer": "1", "material": "a", "thickness_mm": 10}, {"layer": "2", "material": "b", "thick'
        rows = st.clean_rows(text)
        self.assertEqual([r["layer"] for r in rows], ["1"])

    def test_valid_answer_is_read_whole(self):
        text = 'Here you go:\n```json\n{"rows": [{"layer": "1", "material": "a", "thickness_mm": 10}]}\n```'
        self.assertEqual(len(st.clean_rows(text)), 1)

    def test_broken_mask_answer(self):
        text = '{"sensitive": [{"text": "Anna Example", "type": "PERSON"}, {"text": "Exa'
        self.assertEqual(splits.parse_mask(text), [{"text": "Anna Example", "type": "PERSON"}])

    def test_empty_mask_answer_means_nothing_to_mask(self):
        self.assertEqual(splits.parse_mask('{"sensitive": []}'), [])
        self.assertEqual(splits.parse_mask('```json\n{"sensitive": []}\n```'), [])
        with self.assertRaises(splits.SplitError):
            splits.parse_mask("I found nothing.")
        with self.assertRaises(splits.SplitError):
            splits.parse_mask('{"found": []}')

    def test_nothing_usable_raises(self):
        with self.assertRaises(ValueError):
            st.clean_rows("I could not read the sheet.")

    def test_missing_or_repeated_labels_are_renumbered(self):
        text = '{"rows": [{"layer": "", "material": "a"}, {"layer": "", "material": "b"}]}'
        self.assertEqual([r["layer"] for r in st.clean_rows(text)], ["r1", "r2"])
        text = '{"rows": [{"layer": "4", "material": "a"}, {"layer": "4", "material": "b"}, {"layer": "5", "material": "c"}]}'
        self.assertEqual([r["layer"] for r in st.clean_rows(text)], ["4", "4b", "5"])


class MaskTokensTest(unittest.TestCase):
    def test_short_number_does_not_break_longer_numbers(self):
        masked, placeholders = splits.mask("Block 65, layer 165 mm, id 65.", [{"text": "65", "type": "ID"}])
        self.assertIn("165 mm", masked)
        self.assertNotIn(" 65", masked.replace("165", ""))
        self.assertEqual(splits.restore(masked, placeholders), "Block 65, layer 165 mm, id 65.")


    def test_other_case_is_masked_too(self):
        masked, _ = splits.mask("Site: Kaskikuja 3\nHEADER: KASKIKUJA 3", [{"text": "Kaskikuja 3", "type": "ADDRESS"}])
        self.assertNotIn("kaskikuja", masked.lower())
        self.assertEqual(masked.count("[[ADDRESS_1]]"), 2)


class TokenCountTest(unittest.TestCase):
    def test_cached_prompt_tokens_count_as_sent(self):
        line = ('{"type":"turn_end","message":{"role":"assistant","content":[{"type":"text","text":"ok"}],'
                '"provider":"p","model":"m","stopReason":"stop",'
                '"usage":{"input":4,"output":7,"cacheRead":900,"cacheWrite":100,"cost":{"total":0.01}}}}')
        reply = parse_omp(line)
        self.assertEqual((reply.tokens_in, reply.tokens_out), (1004, 7))


class RescoreTest(unittest.TestCase):
    def setUp(self):
        # the task's setup() loads a reference list: use the test one, not the downloaded one
        fixture = Path(__file__).resolve().parent / "fixtures" / "reference.json"
        patcher = mock.patch.dict(os.environ, {"ELFMO_REFERENCE": str(fixture)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_stored_outputs_are_scored_against_the_current_cases(self):
        case = {"expected": {"rows": [exp("1", "stone wool", 50, 5)]}}
        quality = {("c", 1, "all_local", 1): {"status": "ok", "units": 1, "correct": 0, "score": 0.0, "passed": False,
                                              "output": {"rows": [got("1", "stone wool", 50, 5)]}}}
        score_mod.rescore({"task": "kit.tasks.structure_types"}, {("c", 1): case}, quality)
        q = quality[("c", 1, "all_local", 1)]
        self.assertEqual((q["correct"], q["passed"]), (1, True))

    def test_lines_without_output_are_left_alone(self):
        quality = {("c", 1, "x_mine", 1): {"status": "ok", "units": 4, "correct": 3, "score": 0.75, "passed": False}}
        score_mod.rescore({"task": "kit.tasks.structure_types"}, {("c", 1): {"expected": {"rows": []}}}, quality)
        self.assertEqual(quality[("c", 1, "x_mine", 1)]["correct"], 3)


if __name__ == "__main__":
    unittest.main()
