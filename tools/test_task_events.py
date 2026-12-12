"""Only edit in-memory copies. The real reviewed state is a positive control."""

from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import unittest

from graph_plan import (check_events, load_json, parse_json, reviewed_state,
                        validate_graph, validate_state)

ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "research/graph-plan.json"
STATE = ROOT / "research/task-state.json"
EVENTS = ROOT / "research/task-events.jsonl"
NOW = datetime(2026, 12, 12, 18, 30, tzinfo=timezone.utc)


def active():
    return dict(status="in_progress",
                lease=dict(writer="fixture", attempt=1, max_attempts=2,
                           started_utc="2026-12-12T18:00:00Z",
                           expires_utc="2026-12-12T19:00:00Z"))


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.graph = load_json(GRAPH)
        self.tasks, _ = validate_graph(self.graph)
        self.events = [parse_json(line) for line in EVENTS.read_text(encoding="utf-8").splitlines()]
        self.snapshot = load_json(STATE)

    def test_canonical_replay(self):
        self.assertEqual(self.events[0]["denominators"], {"core": 38, "extension": 28, "partner": 18})
        self.assertEqual(reviewed_state(GRAPH, STATE, self.graph, self.tasks),
                         self.snapshot["tasks"])

    def test_drift(self):
        def replay(events, snapshot):
            check_events(events, self.graph, GRAPH, self.tasks, snapshot, ROOT)

        snapshot = self.snapshot["tasks"]
        with self.assertRaisesRegex(ValueError, "disagree"):
            replay(self.events[:-1], snapshot)
        for index, key, value in [(0, "graph_sha256_lf", "0" * 64), (1, "sequence", True),
                                  (1, "writer", self.events[1]["record"]["reviewer"]),
                                  (1, "recorded_utc", "9999-12-12T00:00:00Z"),
                                  (1, "review_sha256_lf", None)]:
            events = deepcopy(self.events)
            events[index][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                replay(events, snapshot)
        events = deepcopy(self.events)
        duplicate = dict(events[-1], sequence=len(events))
        with self.assertRaisesRegex(ValueError, "terminal"):
            replay(events + [duplicate], snapshot)

    def test_fabricated_refs_even_if_snapshot_matches(self):
        for key, value in [("review_ref", ""), ("review_ref", "README.md"),
                           ("reviewer", "fabricated reviewer"), ("reviewer", "/root/review"),
                           ("evidence_refs", ["../outside"]),
                           ("evidence_refs", ["research/missing-00000000.txt"])]:
            event = deepcopy(self.events[1])
            event["record"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_events([self.events[0], event], self.graph, GRAPH, self.tasks,
                             {event["task"]: event["record"]}, ROOT)

    def test_lease_and_retry(self):
        state = self.snapshot
        state["tasks"] = {"G00.01": active()}
        validate_state(state, self.graph, self.tasks, NOW)
        for key, value in [("attempt", True), ("attempt", 3), ("max_attempts", 4),
                           ("writer", " "), ("expires_utc", "2026-12-12T18:30:00Z"),
                           ("started_utc", "2026-12-12T18:30:01Z")]:
            fixture = deepcopy(state)
            fixture["tasks"]["G00.01"]["lease"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_state(fixture, self.graph, self.tasks, NOW)
        state["tasks"] = {"G00.01": self.events[1]["record"],
                          "G00.02": active(), "G00.03": active()}
        with self.assertRaisesRegex(ValueError, "concurrent"):
            validate_state(state, self.graph, self.tasks, NOW)

    def test_retry_history(self):
        events = self.events[:1]
        retry = active()
        retry["lease"]["attempt"] = 2
        for record in [active(), {"status": "blocked"}, retry]:
            events.append(dict(sequence=len(events), recorded_utc="2026-12-12T18:30:00Z",
                               task="G00.01", writer="fixture", record=record, review_sha256_lf=None))
        check_events(events, self.graph, GRAPH, self.tasks, {"G00.01": retry}, ROOT, NOW)
        retry["lease"]["attempt"] = 1
        with self.assertRaisesRegex(ValueError, "sequence"):
            check_events(events, self.graph, GRAPH, self.tasks, {"G00.01": retry}, ROOT, NOW)

    def test_no_retry_shortcuts(self):
        for statuses in [("planned",), ("blocked", "planned"), ("deferred",)]:
            lease = active()
            lease["lease"]["max_attempts"] = 1
            records = [lease] + [{"status": x} for x in statuses]
            events = self.events[:1]
            for record in records:
                events.append(dict(sequence=len(events), recorded_utc="2026-12-12T18:30:00Z",
                                   task="G00.01", writer="fixture", record=record, review_sha256_lf=None))
            with self.subTest(statuses=statuses), self.assertRaises(ValueError):
                check_events(events, self.graph, GRAPH, self.tasks,
                             {"G00.01": records[-1]}, ROOT, NOW)

    def test_alternate_state_needs_events(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state.json"
            state.write_bytes(STATE.read_bytes())
            with self.assertRaisesRegex(ValueError, "requires --events"):
                reviewed_state(GRAPH, state, self.graph, self.tasks)

    def test_authority_types_and_json(self):
        for text in ['{"a":1,"a":2}', '1e500', 'NaN']:
            with self.assertRaises(ValueError):
                parse_json(text)
        for key, value in [("external_authorization_required", "false"),
                           ("external_authorization_required", 0), ("advisers", [" gErG "]),
                           ("owner", "clickbytes/GERG")]:
            fixture = deepcopy(self.graph)
            fixture["tasks"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_graph(fixture)
