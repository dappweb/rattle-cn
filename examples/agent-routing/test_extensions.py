import unittest

from json_scores import compare
from swap import counts, fixed, higher, lower


class AgentExampleTest(unittest.TestCase):
    def test_three_independent_checks(self):
        pairs = 256 * 255
        self.assertEqual(counts(fixed), (pairs, pairs, pairs // 2, 0))
        self.assertEqual(counts(higher), (pairs, pairs, pairs, pairs))
        self.assertEqual(counts(lower), (pairs, 0, pairs, pairs))

    def test_json_score(self):
        expected = {"1": (True, True), "true": (True, False), "1.0": (True, False)}
        for token in ("1", "true", "1.0", '"1"', "null", "false", "0", "2"):
            with self.subTest(token=token):
                raw = '{"tool":"A","score":' + token + "}"
                self.assertEqual(compare(raw), expected.get(token, (False, False)))

    def test_unexpected_reply(self):
        for raw in ("null", "[]", "{}", '{"tool":"B","score":1}',
                    '{"tool":"A","score":1,"text":"ok"}'):
            self.assertEqual(compare(raw), (False, False))


if __name__ == "__main__":
    unittest.main()
