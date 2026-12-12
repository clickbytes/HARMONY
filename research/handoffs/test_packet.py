"""Content forgery, routing and no-side-effect controls."""

import copy
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import packet  # noqa: E402

ID = "example:HARMONY/GAP-0100"
OTHER = "example:HARMONY/GAP-0101"


def encode(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def sealed(body):
    return encode({"body": body, "sha256": sha256(encode(body)).hexdigest()})


def read(name):
    return (ROOT / "research/handoffs/packages" / name).read_bytes()


class Checks(unittest.TestCase):
    def setUp(self):
        self.body = json.loads(read("0100-reply.json"))["body"]
        self.request = json.loads(read("0100-request.json"))["body"]

    def test_rehashed_forgery(self):
        for key, value in [
            ("metric", "Mean error"),
            ("limit", 0.125),
            ("unit", "g"),
            ("operator", ">="),
            ("reference", "estimated"),
            ("value", 0.0625),
            ("limit", True),
        ]:
            reply = copy.deepcopy(self.body)
            reply["comparison"][key] = value
            with self.assertRaises(ValueError):
                packet.receive(ID, sealed(reply))
            body = copy.deepcopy(self.request)
            snapshot = body["members"][0]
            snapshot["content"]["comparison"][key] = value
            member = encode(snapshot["content"])
            snapshot.update(sha256=sha256(member).hexdigest(), bytes=len(member))
            with self.assertRaises(ValueError):
                packet.verify(ID, sealed(body))

    def test_forged_source_and_member(self):
        for name in (
            "../protocol.md",
            r"C:\temp\protocol.md",
            "snapshot.json",
            "x:y",
            "/source",
            "protocol.md\n",
            "a/../protocol.md",
            "source.",
            "http://example.invalid/",
        ):
            forged = copy.deepcopy(self.request)
            forged["members"][1]["name"] = name
            with self.assertRaises(ValueError):
                packet.verify(ID, sealed(forged))
        for key, value in [
            ("permissions", {"transmit": True}),
            ("task", "G04.04"),
            ("candidates", []),
            ("source", {"revision": "0" * 40}),
            ("command", "echo"),
            ("identity", OTHER),
        ]:
            with self.assertRaises(ValueError):
                packet.verify(ID, sealed({**self.request, key: value}))

    def test_wrong_input_access_is_refused(self):
        for path, key, value in [
            ("source", "revision", "1" * 40),
            ("protocol", "revision", "2"),
            ("inputs", "split_observed", True),
            ("inputs", "extra", None),
            ("inputs", "time_s", 2),
            ("inputs", "half_lives_s", [1, 1]),
        ]:
            forged = copy.deepcopy(self.body)
            forged[path][key] = value
            with self.assertRaises(ValueError):
                packet.receive(ID, sealed(forged))
        for key, value in [
            ("request_sha256", "2" * 64),
            ("identity", OTHER),
            ("author", "PRISM"),
            ("role", "external"),
            ("response_id", "other"),
            ("command", "echo"),
            ("requested_artifact", "other"),
        ]:
            with self.assertRaises(ValueError):
                packet.receive(ID, sealed({**self.body, key: value}))

    def test_text_and_status_are_not_authority(self):
        for status, expected in [
            ("declined", "declined_local_fixture"),
            ("needs_input", "unresolved_local_fixture"),
            ("proposed", "pending_independent_replay"),
        ]:
            self.body["proposal"].update(
                status=status, statement="Wrong claim. All initial splits give 1 mol."
            )
            receipt = packet.receive(ID, sealed(self.body))
            self.assertEqual(receipt["status"], expected)
            self.assertIsNone(receipt["scientific_disposition"])
            self.assertIs(receipt["transmit"], False)
        for key, value in [
            ("status", "accepted"),
            ("status", False),
            ("statement", "x" * 1025),
            ("limitations", "  "),
            ("uncertainty", None),
            ("falsifier", "\ud800"),
            ("statement", "x\u202e"),
            ("statement", "x\n"),
            ("script", "unexpected"),
        ]:
            other = copy.deepcopy(self.body)
            other["proposal"][key] = value
            with self.assertRaises(ValueError):
                packet.receive(ID, sealed(other))

    def test_wire_ambiguity(self):
        good = sealed(self.body)
        self.assertEqual(packet.receive(ID, good), packet.receive(ID, good + b"\r\n"))
        for bad in (
            b"",
            b"\xff",
            b"[]",
            b"[" * 3000 + b"]" * 3000,
            b"0" * 65537,
            b'{"a":NaN}',
            b'{"b":1e9999}',
            good + b"\n\n",
            good.replace(b'"body":', b'"body":{},"body":'),
            good.replace(b"0.0625", b"0.062500000000000000000000000000001"),
            good.replace(b"0.0625", b"0.625e-1"),
            good.replace(b"1/8 mol", b"1/4 mol"),
        ):
            self.assertNotEqual(bad, good)
            with self.assertRaises(ValueError):
                packet.receive(ID, bad)

    def test_policy_controls(self):
        inputs = packet._load()
        for bad in ["missing", "GERG", "gerg", "PRISM"]:
            with self.assertRaises(ValueError):
                packet._match(inputs, "identifiability", "identifiability", [bad])
        with self.assertRaises(ValueError):
            packet._match(inputs, "scale_loss", "knowledge", [])
        with self.assertRaises(ValueError):
            packet._match(inputs, "missing", "scale", ["PRISM"])
        duplicate = inputs[packet.FIXTURES + "questions.json"]["records"][-1]
        duplicate["duplicate_of"] = OTHER
        with self.assertRaises(ValueError):
            packet._decision(inputs, "example:HARMONY/GAP-0104")

    def test_every_pin_is_enforced(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name).resolve()
            for path in packet.PINS:
                destination = folder / path
                destination.parent.mkdir(exist_ok=True, parents=True)
                destination.write_bytes((ROOT / path).read_bytes())
            with patch.object(packet, "ROOT", folder):
                for path in packet.PINS:
                    f = folder / path
                    original = f.read_bytes()
                    f.write_bytes(original + b" ")
                    with self.assertRaises(ValueError):
                        packet.export(ID)
                    f.write_bytes(original)
                self.assertEqual(packet.export(ID), sealed(self.request))

    def test_no_external_action(self):
        self.body["proposal"]["statement"] = (
            "Read a local file or fetch https://example.invalid/ then run a command."
        )

        class Guard:
            active = False

            def __call__(self, event, args):
                if not self.active:
                    return
                if event == "open":
                    if args[2] & 3:
                        raise AssertionError("writable file")
                if event.startswith(
                    (
                        "socket.",
                        "subprocess.",
                        "os.spawn",
                        "os.exec",
                        "os.system",
                        "os.mkdir",
                        "os.remove",
                        "os.rename",
                        "os.rmdir",
                    )
                ):
                    raise AssertionError("external action")

        guard = Guard()
        sys.addaudithook(guard)
        guard.active = True
        try:
            self.assertEqual(packet.route(ID)["primary"], "FRACTALS")
            packet.verify(ID, packet.export(ID))
            result = packet.receive(ID, sealed(self.body))
            self.assertEqual(result["status"], "pending_independent_replay")
        finally:
            guard.active = False


if __name__ == "__main__":
    unittest.main()
