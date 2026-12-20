import base64
import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import check_counter as cc


class CounterTest(unittest.TestCase):
    def setUp(self):
        self.snapshot = cc.read_data("devnet.json")
        self.result = self.snapshot["response"]["result"]
        self.program, self.data = self.result["value"]
        self.info = self.data["data"]["parsed"]["info"]

    def test_fixed_sample(self):
        report = cc.compare(self.snapshot, "snapshot")
        self.assertEqual(report["matching_ids"], ["A"])
        self.assertEqual([r["size"] for r in report["results"]], [4728, 2424, 2256])
        self.assertEqual([r["first_difference_offset"] for r in report["results"]], [None, 24, 24])
        self.assertEqual(report["chain"]["read_slot"], 534918611)
        self.assertEqual(report["chain"]["deployment_slot"], 534600340)
        self.assertTrue(report["chain"]["upgradeable"])
        self.assertEqual(report["chain"]["sha256"],
                         "dd15f79609900315e957f2574196982e0e5d3335a713603edd9d3fa9188dfd3f")
        self.assertEqual([raw[24] for _, raw in cc.bundled()], [224, 0, 0])

    def test_default_offline_json(self):
        with patch.object(cc, "fetch", side_effect=AssertionError("unexpected request")):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(cc.main(["--json"]), 0)
        self.assertEqual(json.loads(output.getvalue())["mode"], "snapshot")

    def test_authority_removed(self):
        self.info["authority"] = None
        self.assertFalse(cc.parse_snapshot(self.snapshot)[0]["upgradeable"])

    def test_missing_authority_is_unknown(self):
        del self.info["authority"]
        with self.assertRaises(KeyError):
            cc.parse_snapshot(self.snapshot)

    def test_wrong_program_data(self):
        self.program["data"]["parsed"]["info"]["programData"] = cc.PROGRAM
        with self.assertRaises(ValueError):
            cc.parse_snapshot(self.snapshot)

    def test_wrong_loader(self):
        self.data["owner"] = cc.PROGRAM
        with self.assertRaises(ValueError):
            cc.parse_snapshot(self.snapshot)

    def test_wrong_role(self):
        self.program["executable"] = False
        with self.assertRaises(ValueError):
            cc.parse_snapshot(self.snapshot)

    def test_wrong_network(self):
        self.snapshot["network"] = "wrong"
        with self.assertRaises(ValueError):
            cc.parse_snapshot(self.snapshot)

    def test_bad_data(self):
        for raw in ["?", "", base64.b64encode(b"A"*100).decode()]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.info["data"][0] = raw
                cc.parse_snapshot(self.snapshot)

    def test_inconsistent_slots(self):
        self.info["slot"] = self.result["context"]["slot"] + 1
        with self.assertRaises(ValueError):
            cc.parse_snapshot(self.snapshot)

    def test_change_same_size(self):
        raw = bytearray(base64.b64decode(self.info["data"][0]))
        raw[101] ^= 1
        self.info["data"][0] = base64.b64encode(raw).decode()
        changed = cc.compare(self.snapshot, "snapshot")
        self.assertEqual(changed["matching_ids"], [])
        self.assertEqual(changed["results"][0]["first_difference_offset"], 101)

    def test_changed_sample(self):
        dataset = cc.read_data("builds.json")
        dataset["builds"][0]["sha256"] = "0" * 64
        with patch.object(cc, "read_data", return_value=dataset), self.assertRaises(ValueError):
            list(cc.bundled())

    def test_length_and_zero_padding(self):
        self.assertIsNone(cc.first_difference(b"ab", b"ab"))
        self.assertEqual(cc.first_difference(b"ab", b"ab\x00"), 2)
        self.assertEqual(cc.first_difference(b"ab\x00", b"ab"), 2)
        self.assertEqual(cc.first_difference(b"ad", b"bd"), 0)

    def test_artifact_codes(self):
        raw = next(cc.bundled())[1]
        with TemporaryDirectory() as temp:
            f = Path(temp) / "test.so"
            for body, expected in [(raw, 0), (raw + b"\x00", 1), (b"text", 2)]:
                with self.subTest(code=expected):
                    f.write_bytes(body)
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(cc.main(["--artifact", str(f)]), expected)

    def test_unavailable_rpc_does_not_return_a_snapshot_match(self):
        with patch.object(cc, "fetch", side_effect=TimeoutError("timeout")), \
             contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cc.main(["--live", "--json"]), 2)
            self.assertEqual(out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
