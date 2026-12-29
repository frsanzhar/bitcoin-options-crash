"""Exercise archive pagination without a network connection."""
import unittest

from fetch import trades


def trade(t, ident):
    return {"timestamp": t, "trade_id": ident}


class PaginationTest(unittest.TestCase):
    def test_replays_split_millisecond(self):
        rows = [trade(1, "a"), trade(2, "b"), trade(2, "c"), trade(3, "d")]

        def request(start, end):
            self.assertEqual(end, 4)
            if start == 1:
                return {"trades": rows[:2], "has_more": True}
            self.assertEqual(start, 2)
            return {"trades": rows[1:], "has_more": False}

        self.assertEqual(list(trades(1, 4, request)), rows)

    def test_fails_closed_on_bad_pages(self):
        for batch, more in [([], True), ([trade(1, "a")], True),
                            ([trade(4, "a")], False),
                            ([trade(2, "b"), trade(1, "a")], False),
                            ([trade(1, "a"), trade(2, "a")], False)]:
            with self.subTest(batch=batch), self.assertRaises(ValueError):
                list(trades(1, 4, lambda *_: {"trades": batch, "has_more": more}))
