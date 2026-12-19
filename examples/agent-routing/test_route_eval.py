import io
import json
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path

from route_eval import checks, demo


class RoutingContractTest(unittest.TestCase):
    def test_all_cases(self):
        cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
        expected = {
            "invented": (True, False, False, False),
            "wrong-tool": (True, True, False, False),
            "tie": (True, True, True, False),
            "valid-b": (True,) * 4,
            "valid-a": (True,) * 4,
            "valid-tie": (True,) * 4,
        }
        self.assertCountEqual([row["kind"] for row in cases], expected.keys())
        for row in cases:
            self.assertEqual(checks(row["a"], row["b"], row["reply"]), expected[row["kind"]])

    def test_counts(self):
        with redirect_stdout(io.StringIO()):
            actual = demo()
        self.assertEqual(actual, {
            "固定 A 和 255": [65536, 511, 256, 256],
            "最高分配给 A": [65536, 65536, 32896, 32896],
            "同分时选 B": [65536, 65536, 65536, 65280],
            "同分时选 A": [65536] * 4,
        })

    def test_invalid_payloads(self):
        for reply in [None, [], {}, {"tool": "A"}, {"tool": "C", "score": 1},
                      {"tool": "A", "score": 1, "other": "x"},
                      *({"tool": "A", "score": v} for v in [True, -1, 256, "1", 1.0])]:
            self.assertEqual(checks(1, 0, reply), (False,) * 4)
        for bad in [-1, 256, True, 3.5, None]:
            with self.assertRaises(ValueError):
                checks(bad, 0, {"tool": "A", "score": 1})

    def test_final_rule_matches_reference(self):
        # 另写一份参考实现，用稳定排序处理并列，覆盖边界和两个候选分数。
        for a, b in product(range(256), repeat=2):
            ref = max([("A", a), ("B", b)], key=lambda row: row[1])
            for tool, score in product(("A", "B"), {a, b, 0, 255}):
                reply = {"tool": tool, "score": score}
                self.assertEqual(checks(a, b, reply)[-1], (tool, score) == ref)


if __name__ == "__main__":
    unittest.main()
