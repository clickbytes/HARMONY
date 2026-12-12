"""Independent negative process and record controls for the local reference."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"adapters/external"))

import adapter as ref  # noqa: E402

CASE = json.loads((ref.SOURCE.parent/"coupled.json").read_bytes())
REQUEST = ref.encode(CASE)


class Reference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.good = ref.run(REQUEST)
        cls.record = json.loads(cls.good)
        cls.result = cls.record["result"]

    def test_bad_request_never_launches(self):
        incorrect = [b"", b"[]", b"{}\x00", b"\xff", b" "*1025,
                     b"["*1010+b"]", b'{"a":NaN}', b'{"a":Infinity}', b'{"a":1e9999}',
                     b'{"cells":16,'+REQUEST[1:], b'{"cell\\u0073":16,'+REQUEST[1:]]
        for k in CASE:
            incorrect.append(ref.encode({a: b for a, b in CASE.items() if a != k}))
        for key in ["path", "args", "executable", "url", "source", "timeout",
                    "command", "environment", "method", "engine", "seed", "worker"]:
            incorrect.append(ref.encode(dict(CASE, **{key: "unsupported"})))
        for grid in [True, -1, 0, 3, 5, 65, 16., "16", 1 << 64, {}, None]:
            incorrect.append(ref.encode(dict(CASE, cells=grid)))
        for wrong in [[], {}, "COUPLED", "coupled\n", 0, "unregistered"]:
            incorrect.append(ref.encode(dict(CASE, profile=wrong)))
        for unit in CASE["units"]:
            incorrect.append(ref.encode(dict(CASE, units={**CASE["units"], unit: "unknown"})))
        incorrect.append(ref.encode(dict(CASE, format="harmony.external.column/2")))
        with patch.object(ref.subprocess, "run") as launch:
            for raw in incorrect:
                with self.subTest(raw=raw[:90]), self.assertRaises(ref.Refused):
                    ref.run(raw)
            launch.assert_not_called()
        print("pre-launch refusals", len(incorrect))

    def test_bad_worker_responses(self):
        invalid = [b"", self.good[:200], b"{}", b"null", b"0"*65537,
                   ref.encode(self.result)+b"\n", b'{"extra":false,'+ref.encode(self.result)[1:]]
        for key, wrong in [("evaluations", 0), ("evaluations", True),
                           ("samples_mol_m3", []), ("samples_mol_m3", {})]:
            invalid.append(ref.encode({**self.result, key: wrong}))
        for wrong in (-1.0, 1.01, 1, None, False, 0.0, "1"):
            result = deepcopy(self.result)
            result["samples_mol_m3"][-1][1][-1] = wrong
            invalid.append(ref.encode(result))
        for level in range(3):
            result = deepcopy(self.result)
            data = result["samples_mol_m3"]
            for _ in range(level):
                data = data[-1]
            data.pop()
            invalid.append(ref.encode(result))
        fails = [(0, data, b"") for data in invalid]
        fails.extend([(1, ref.encode(self.result), b""), (0, ref.encode(self.result), b"failure")])
        for i, (code, out, err) in enumerate(fails):
            job = subprocess.CompletedProcess([], code, stdout=out, stderr=err)
            with self.subTest(i=i), patch.object(ref.subprocess, "run", return_value=job), \
                    self.assertRaises(ref.Refused):
                ref.run(REQUEST)
        print("simulated worker refusals", len(fails))

    def test_pins(self):
        # Alter expected pins only, leaving every installed byte intact.
        for key in ("python", "machine", "runtime", "executable"):
            with patch.dict(ref.PIN, {key: "other"}), self.assertRaises(ref.Refused):
                ref.run(REQUEST)
        for package in ("numpy", "scipy"):
            for key in ("version", "sources", "license"):
                with patch.dict(ref.PIN[package], {key: "other"}), self.assertRaises(ref.Refused):
                    ref.check_environment()

    def test_record_tampering(self):
        invalid = [b"", self.good[:-3], b" "*65537, b"{}", ref.encode(CASE)]
        for field in self.record:
            invalid.append(ref.encode({key: val for key, val in self.record.items() if key != field}))
        for key in self.record["sha256"]:
            obj = deepcopy(self.record)
            obj["sha256"][key] = "0"*64
            invalid.append(ref.encode(obj))
        obj = deepcopy(self.record)
        obj["settings"]["engine"] = "native"
        obj["sha256"]["settings"] = ref.digest(ref.encode(obj["settings"]))
        invalid.append(ref.encode(obj))
        obj = deepcopy(self.record)
        obj["environment"]["scipy"]["version"] = "other"
        obj["sha256"]["environment"] = ref.digest(ref.encode(obj["environment"]))
        invalid.append(ref.encode(obj))
        with patch.object(ref.subprocess, "run") as launch:
            for i, data in enumerate(invalid):
                with self.subTest(i=i), self.assertRaises(ref.Refused):
                    ref.replay(data)
            launch.assert_not_called()
        print("metadata refusals", len(invalid))

    def test_decimal_precision_before_launch(self):
        marker = b'"clock_s":[0.0,0.1,'
        self.assertEqual(self.good.count(marker), 1)
        with patch.object(ref.subprocess, "run") as launch:
            for replacement in [b"1e-9999,0.1", b"-1e-9999,0.1", b"0.0,0.10000000000000000001",
                                b"0.0,0.09999999999999999999", b"1e-999999999999999999999,0.1"]:
                changed = self.good.replace(marker, b'"clock_s":[' + replacement + b',')
                with self.subTest(token=replacement), self.assertRaises(ref.Refused):
                    ref.replay(changed)
            launch.assert_not_called()

    def test_recomputed_hash_is_insufficient(self):
        # A fabricated but balanced, correctly dimensioned history.
        for key in ("history", "work", "request"):
            obj = deepcopy(self.record)
            if key == "history":
                obj["result"]["samples_mol_m3"][-1] = obj["result"]["samples_mol_m3"][0]
            elif key == "work":
                obj["result"]["evaluations"] += 1
            else:
                obj["request"]["profile"] = "static"
            fake = ref.envelope(obj["request"], obj["result"], ref.code_hash())
            with self.subTest(key=key), self.assertRaisesRegex(ref.Refused, "different replay"):
                ref.replay(ref.encode(fake))

    def test_deadline_and_recovery(self):
        started = time.perf_counter_ns()
        with self.assertRaisesRegex(ref.Refused, "timed out") as caught:
            ref._invoke(CASE, seconds=0.001)
        self.assertIsInstance(caught.exception.__cause__, subprocess.TimeoutExpired)
        print("real 1 ms deadline, elapsed ns", time.perf_counter_ns()-started)
        self.assertEqual(ref.run(REQUEST), self.good)
        self.assertEqual(ref.replay(self.good), self.good)

    def test_cli_no_partial_data(self):
        for command, data in [("run", b"[]"), ("run", REQUEST+b"null"),
                              ("run", b" "*1025), ("replay", REQUEST),
                              ("replay", self.good[:300]), ("other", REQUEST)]:
            proc = subprocess.run([sys.executable, "-I", "-B", ref.SOURCE, command],
                                  input=data, capture_output=True, timeout=10)
            self.assertEqual((proc.returncode, proc.stdout), (2, b""))
            self.assertTrue(proc.stderr)

    def test_fixed_process(self):
        good = subprocess.CompletedProcess([], 0, stdout=ref.encode(self.result), stderr=b"")
        with patch.object(ref.subprocess, "run", return_value=good) as call:
            self.assertEqual(ref.run(REQUEST), self.good)
        args, kwargs = call.call_args
        self.assertEqual(args, ([sys.executable, "-I", "-B", str(ref.SOURCE), "--worker"],))
        self.assertIs(kwargs["shell"], False)
        self.assertEqual(kwargs["input"], REQUEST)
        self.assertEqual(kwargs["timeout"], 15.0)
        self.assertEqual(kwargs["env"]["OPENBLAS_NUM_THREADS"], "1")
        self.assertNotIn("PYTHONPATH", kwargs["env"])


if __name__ == "__main__":
    unittest.main()
