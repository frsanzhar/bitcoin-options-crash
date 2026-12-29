"""Small manufactured tapes isolate the assumptions in the event study."""
import unittest

from fetch import MINUTE, START
from study import BASE_END, bucket, estimate, panel, spreads, summarize, utc, variance_change


def print_at(t, iv, index=100, **kwargs):
    return dict(timestamp=t, index_price=index, instrument_name="BTC-11OCT25-100-P",
                iv=iv, block_trade_id="", combo_id="", **kwargs)


def atm(rows):
    return {r["end_utc"]: r for r in panel(rows)
            if r["expiry"] == "11OCT25" and r["bucket"] == "atm"}


class StudyTest(unittest.TestCase):
    def test_bands_and_sides(self):
        for k, side, expected in [(90, "P", "put"), (97, "P", "atm"), (103, "C", "atm"),
                                  (110, "C", "call"), (111, "C", None), (91, "C", None),
                                  (107, "P", None)]:
            self.assertEqual(bucket(k, 100, side, .03), expected)
        self.assertIsNone(bucket(102, 100, "P", .015))

    def test_no_lookahead_at_boundaries_or_forward_fill(self):
        rows = [print_at(START, 30)] * 5 + [print_at(BASE_END - 1, 40)] * 5
        rows += [print_at(BASE_END, 55)] * 5
        data = atm(rows)
        self.assertIsNone(data[utc(START + 15 * MINUTE)]["base_iv"])
        self.assertEqual(data[utc(BASE_END)]["base_iv"], 35)
        self.assertIsNone(data[utc(BASE_END)]["change_pp"])
        self.assertEqual(data[utc(BASE_END + 15 * MINUTE)]["change_pp"], 20)
        self.assertIsNone(data[utc(BASE_END + 30 * MINUTE)]["iv"])

    def test_exclusions_and_thin_cells(self):
        rows = [print_at(START, 30)] * 9 + [print_at(BASE_END, 60)] * 4
        for extra in [{"iv": 0}, {"iv": "nan"}, {"block_trade_id": "b"}, {"combo_id": "c"}]:
            rows.append({**print_at(BASE_END, 50), **extra})
        cell = atm(rows)[utc(BASE_END + 15 * MINUTE)]
        self.assertEqual(cell["n"], 4)
        self.assertIsNone(cell["iv"])
        self.assertIsNone(cell["base_iv"])

    def test_trough_is_common_and_peak_is_separate(self):
        rows = ([print_at(START, 30)] * 10 + [print_at(BASE_END, 40, 98)] * 5
                + [print_at(BASE_END + 15 * MINUTE, 60)] * 5)
        stats = list(summarize(list(panel(rows)), "test"))
        self.assertEqual({s["trough_end_utc"] for s in stats}, {"2025-10-10 14:15"})
        self.assertEqual(stats[1]["trough_change_pp"], 10)
        self.assertEqual(stats[1]["first_10pp_utc"], "2025-10-10 14:15")
        self.assertEqual(stats[1]["peak_change_pp"], 30)
        self.assertIsNone(stats[1]["final_change_pp"])

    def test_spreads_match_time_and_require_both_sides(self):
        rows = [print_at(START, 30)] * 10 + [print_at(BASE_END, 60)] * 5
        rows.extend([{**print_at(START, 40), "instrument_name": "BTC-26DEC25-100-C"}] * 10)
        rows.extend([{**print_at(BASE_END, 42), "instrument_name": "BTC-26DEC25-100-C"}] * 5)
        paired = list(spreads(panel(rows)))
        self.assertEqual(paired[8]["front_minus_dec_pp"], 28)
        self.assertIsNone(paired[8]["11OCT25_put_minus_call_pp"])
        self.assertIsNone(paired[9]["front_minus_dec_pp"])

    def test_equal_contract_weight_and_variance_units(self):
        prints = [("a", 30)] * 4 + [("b", 70)]
        self.assertEqual(estimate(prints, 5, False), 30)
        self.assertEqual(estimate(prints, 5, True), 50)
        self.assertAlmostEqual(variance_change("11OCT25", START, 50, 30),
                               (2500 - 900) * 20 / (24 * 365))
