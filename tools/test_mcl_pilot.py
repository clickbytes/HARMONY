"""Offline checks for the local scoring key and both H7 readers."""

import json
import unittest
from unittest.mock import patch

import mcl_pilot as pilot


def synthetic_archive():
    """Exercise all call IDs in a different order with unit token counts."""
    rows = []
    for case, (time, proposal, opened) in pilot.H7.items():
        calls = []

        def append(role, **answer):
            calls.append({
                "id": f"h7-{case}-{role}",
                "answer": json.dumps(answer),
                "usage": {"input_tokens": 2, "cached_input_tokens": 1, "output_tokens": 1},
            })

        append("source", confirmed=time, proposed=proposal, open=opened)
        for layout in ("dialect", "json"):
            append(layout + "-proposal", proposed=proposal)
            append(layout + "-dispatch", time=time, open=opened)
        rows.append({"case": case, "calls": list(reversed(calls))})
    return rows


class Pilot(unittest.TestCase):
    def test_both_messages_preserve_every_field_and_decision(self):
        for case, stock in (("observed", "FAIL"), ("boundary", "PASS"), ("missing", "UNKNOWN")):
            data = pilot.fixture(case)
            js, labels = (pilot.messages(data, fmt) for fmt in ("json", "labels"))
            self.assertEqual(js["L0"], labels["L0"])
            self.assertEqual(json.loads(js["L1"]), data)
            fields = [pair.split("=") for pair in labels["L1"].split()]
            self.assertEqual(len(fields), len(data))
            self.assertEqual({k: json.loads(v) for k, v in fields}, data)
            pilot.score(data, json.dumps({"balance": "PASS", "stock": stock}))

    def test_independent_balance_failure(self):
        data = pilot.fixture("boundary")
        data["balance_error"] *= 2
        self.assertEqual(pilot.verdict(data), {"stock": "PASS", "balance": "FAIL"})

    def test_refuse_bad_replies_and_input_drift(self):
        data = pilot.fixture("observed")
        for reply in ('{"stock":"PASS","balance":"PASS"}', '{"balance":"PASS"}',
                      '{"stock":"FAIL","balance":"PASS","permission":true}',
                      '{"stock":"PASS","stock":"FAIL","balance":"PASS"}', 'not json'):
            with self.subTest(reply=reply), self.assertRaises(ValueError):
                pilot.score(data, reply)
        with self.assertRaisesRegex(ValueError, "changed evidence"):
            pilot.pinned_text(pilot.AUDIT, "0" * 64)

    def test_h7_shared_extraction_is_counted_once_per_arm(self):
        result = pilot.replay(synthetic_archive())
        self.assertEqual(result["archived_answers"], 20)
        for arm in ("json", "dialect"):
            self.assertEqual(result["tokens_per_arm"][arm],
                             {"input": 24, "cached_input": 12, "output": 12})

    def test_h7_requires_verified_checkout(self):
        with patch.object(pilot.sources, "check", side_effect=ValueError("no checkout")) as check:
            with self.assertRaisesRegex(ValueError, "no checkout"):
                pilot.replay_archive()
            check.assert_called_once_with(pilot.ROOT, required=["model-context-language"])

    def test_h7_rejects_missing_duplicate_or_wrong_answers(self):
        rows = synthetic_archive()
        for bad in (rows[:-1], rows + rows[:1]):
            with self.assertRaises(ValueError):
                pilot.replay(bad)
        calls = rows[0]["calls"]
        calls.append(calls[0])
        with self.assertRaisesRegex(ValueError, "repeated"):
            pilot.replay(rows)
        calls.pop()
        calls.pop()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            pilot.replay(rows)
        rows = synthetic_archive()
        press = next(row for row in rows if row["case"] == "press")
        call = next(c for c in press["calls"] if c["id"].endswith("json-dispatch"))
        call["answer"] = '{"time":"07:40","open":["ink"]}'
        with self.assertRaisesRegex(ValueError, "mismatch"):
            pilot.replay(rows)


if __name__ == "__main__":
    unittest.main()
