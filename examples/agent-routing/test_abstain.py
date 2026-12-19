import unittest
from itertools import product

from abstain import check_call, check_when, counts


class ThresholdTest(unittest.TestCase):
    def test_always_abstain(self):
        self.assertEqual(counts(), (10201, 3600, 6601))

    def test_boundary_and_tie(self):
        # 每条规则单独使用时，都有会被放过的错误。
        scores = {"A": 60, "B": 59}
        self.assertTrue(check_call(scores, None))
        self.assertFalse(check_when(scores, None))
        self.assertTrue(check_when(scores, "B"))
        self.assertFalse(check_call(scores, "B"))
        for action in ("A", "B"):
            tie = {"A": 60, "B": 60}
            self.assertTrue(check_call(tie, action) and check_when(tie, action))
        self.assertFalse(check_call(scores, ["A"]))

    def test_all_actions(self):
        # 用分情况列举的合法输出集合做独立对照，不复用被测函数和常量。
        for a, b in product(range(101), repeat=2):
            allowed = set()
            if a < 60 and b < 60:
                allowed.add(None)
            if a >= 60 and a >= b:
                allowed.add("A")
            if b >= 60 and b >= a:
                allowed.add("B")
            scores = {"A": a, "B": b}
            for tool in (None, "A", "B", "C"):
                ok = check_call(scores, tool) and check_when(scores, tool)
                self.assertEqual(ok, tool in allowed, (a, b, tool))


if __name__ == "__main__":
    unittest.main()
