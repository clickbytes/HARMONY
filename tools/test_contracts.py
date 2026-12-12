"""Independent draft-schema checks. The Rust executable does not need jsonschema."""
import copy
import unittest
from pathlib import Path

from graph_plan import load_json

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs/spec"
FIXTURES = ROOT / "tests/fixtures"


@unittest.skipIf(Draft202012Validator is None, "optional Python jsonschema unavailable")
class Contracts(unittest.TestCase):
    def validator(self, name):
        schema = load_json(SPEC / f"{name}-v1.schema.json")
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema)

    def test_scenario_shape_and_semantics_are_distinct(self):
        v = self.validator("scenario")
        for name in ("exchange", "thermal"):
            v.validate(load_json(SPEC / f"{name}.json"))
        for name in ("missing-unit", "unit", "unknown"):
            self.assertFalse(v.is_valid(load_json(FIXTURES / f"invalid/{name}.json")))
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            load_json(FIXTURES / "invalid/duplicate.json")
        # These need the reader's lexical and numerical checks.
        for name in ("underflow", "domain"):
            v.validate(load_json(FIXTURES / f"invalid/{name}.json"))

    def test_status(self):
        v = self.validator("status")
        for name in ("valid", "invalid"):
            status = load_json(FIXTURES / f"status-{name}.json")
            v.validate(status)
            self.assertFalse(v.is_valid({**status, "unexpected": True}))
            self.assertFalse(v.is_valid({**status, "status": "completed"}))

    def test_manifest(self):
        v = self.validator("run")
        common = dict(
            format="harmony.run/1-draft", run_id="a-1", scenario_id="exchange",
            scenario_format="harmony.scenario/1-draft", model="closed_pair/1",
            solver="closed_pair/exact-f64-v1", command=["harmony", "run"],
            platform="test", executable_version="fixture", executable_sha256="0" * 64,
            randomness="none", input_sha256="1" * 64, unit="mol",
        )
        ok = dict(common, status="completed", rows=31, last_valid_s=30,
                  trace_sha256="2" * 64, max_abs_balance_residual=0, balance_unit="mol")
        failed = dict(common, status="failed", rows=0, last_valid_s=None,
                      error_code="io", message="test fixture")
        for valid in (ok, failed, {**failed, "rows": 1, "last_valid_s": 0}):
            v.validate(valid)
            for key in valid:
                partial = copy.copy(valid)
                del partial[key]
                self.assertFalse(v.is_valid(partial), key)
        for changes in ({"balance_unit": "J"}, {"rows": 0}, {"last_valid_s": None},
                        {"input_sha256": "0" * 63 + "\n"}, {"error_code": "io"}):
            self.assertFalse(v.is_valid({**ok, **changes}))
        self.assertFalse(v.is_valid({**failed, "trace_sha256": "a" * 64}))
        self.assertFalse(v.is_valid({**failed, "last_valid_s": 0}))
        self.assertFalse(v.is_valid({**failed, "rows": 1, "last_valid_s": 30}))
        self.assertFalse(v.is_valid({**failed, "rows": 2, "last_valid_s": 0}))
        v.validate({**failed, "rows": 2, "last_valid_s": 0.1})
