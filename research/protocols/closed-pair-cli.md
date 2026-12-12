# Closed-pair application · development protocol 1

12 December 2026. HARMONY, one local writer (Codex). Base `b4123c6abd8fa2eb746b839aa903013ecef026f1`. Record G01.02, G01.03 and G01.04 separately with their actual readiness, attempts and scope. No gate may be inferred from this protocol. The starting [model contract](../../docs/MODEL_CONTRACT.md), [CLI proposal](../../docs/CLI.md), [worked cases](../../docs/PROJECTS.md) and [numerical experiment](exchange.md) define the reference. All data are synthetic.

## Frozen inputs and question

Can a separate offline process validate, simulate and verify both documented interpretations without a source checkout, detect changed records and retain an independently checkable error bound? Input SHA-256 over UTF-8 with LF for source identity (individual runs hash original bytes without conversion).

```text
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
00bd77083fffd9f6d16aa5be6e71e37767328c04f12bfabe2122fba9d706015b  docs/spec/scenario-v1.schema.json
5f7e84442efc9e16e6afd40c341c1edd2f8a57f7cf5993c3bf599eb49a40b797  docs/CLI.md
b5ca1f3b432f4587275edf2604985c33f3968f91c5eb168d46dc11481b5e3a94  docs/MODEL_CONTRACT.md
6404b09ecc275f9911862e967fddce95b0dfeb74472180dd88a9d17f4c2db3d3  src/exchange.rs
```

## Acceptance controls

- G01.02. Retain the exact old input files. Accept both in the same reader. Reject unknown, missing, null and duplicate fields, nonobjects, unsupported identities, malformed UTF-8, incompatible units, negative or nonfinite data, positive decimals lost to zero, overflowing sums and end times, non-increasing schedules and any unsupported requested stock. Require 1–1,000,000 intervals. Inputs at most 64 KiB. Validate before reserving output. Separate syntax, schema and semantic results. Version status, error and final manifest formats.
- G01.03. Build one local Rust binary. Use working directories with spaces. Require one parseable JSON object on stdout in JSON mode. Invalid input exits 2, I/O errors including an existing output exit 3, computation or integrity failure exits 4. No successful record on failure. Never replace earlier data. Save the original scenario and trace, exact input, output and executable SHA-256, native unit and balance. Publish the completion marker last. Reject absent, interrupted, truncated, altered and rehashed-but-wrong data. Verify using independently retained original input where available. Imported manifests never direct execution or file paths.
- G01.04. Run both examples in separate fresh consumer directories. Check exact times 0 through 30 s at one-second intervals and both stock columns. Use independent 80-digit Decimal relaxation of A about 0.25 mol and B by conservation (1e−14 mol absolute per stock and balance). Compare the nine-place example within 5.0001e−10 mol. For thermal use the heat-capacity-weighted mean and temperature difference with 2 and 6 J/K, 0.30 W/K, 310 and 300 K initially, and 300 K reference. Temperature tolerance 1e−12 K, energy and balance 1e−12 J, including the 20-fold fixture relation. Reject a changed reference or wrong unit. Report peak errors, bytes and cost. Two interpretations count as one family.

**Resource and stop rules.** Local CPU, two Cargo jobs, offline pinned dependencies after reviewing their metadata, at most 120 s per command, no external writes. Preserve failures, stop at each review boundary or the session deadline. No performance, empirical or cross-family claim. Keep the comparison outside the runner.
