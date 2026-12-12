# Command-line interface proposal

[Home](../README.md) · [Model contract](MODEL_CONTRACT.md) · [Scenarios](PROJECTS.md) · [Run the existing example](EXPERIMENTS.md)

**Draft interface.** There is no `harmony` executable yet. The commands below specify planned behavior. The JSON files are documentation fixtures and cannot be passed to the Cargo example.

## First two commands

A researcher should be able to call one locally installed binary from any project. From the HARMONY root the intended session is

```sh
harmony validate docs/spec/exchange.json
harmony run docs/spec/exchange.json --out runs/exchange-001
harmony run docs/spec/thermal.json --out runs/thermal-001
```

`validate` checks the file and reports the model, units, row count and final time without creating a run. `run` performs the same checks, evaluates the trajectory and writes a new directory. Neither command modifies the input or requires a service. Add `--json` to either for a single UTF-8 JSON object on stdout. Logs and diagnostics use stderr. Exit codes remain the same in both modes.

Example proposed output for `harmony validate docs/spec/exchange.json --json`

```json
{"format":"harmony.status/1-draft","status":"valid","id":"exchange","model":"closed_pair/1","unit":"mol","rows":31,"end_s":30}
```

## Scenario contract

[JSON Schema](spec/scenario-v1.schema.json) · [Exchange input](spec/exchange.json) · [Thermal input](spec/thermal.json)

The first version deliberately accepts one law, two compatible stocks and a uniform output clock. Use UTF-8 JSON. Resolve input and output paths relative to the caller's working directory. File contents cannot execute code, fetch URLs or reference other files. The scenario ID is a label, never an output path.

| Field | Rule |
|---|---|
| format, model | Select the file format and the mathematical law independently. Reject unsupported versions. |
| id | Local label of 1–64 lowercase letters, digits, underscores or hyphens starting with a letter |
| provenance | Only synthetic parameters in this draft. Their derivation belongs in the accompanying experiment record. |
| unit | Either mol for both stocks or J for both. The runner performs no conversion. |
| initial | Nonnegative initial amounts a and b in the selected unit |
| rates_per_s | Nonnegative first-order rates a_to_b and b_to_a in inverse seconds |
| sampling | Positive period_s and 1 to 1,000,000 integer intervals. This draft cap limits output volume. |

Validate structure against the schema. Also reject duplicate object keys before deserialization, nonfinite f64 inputs or sums, positive values that underflow to zero, nonfinite final time and non-increasing output times. A schema check alone cannot guarantee these conditions. Reject unknown keys, missing data and nulls. Never substitute zero for missing values.

For index i from 0 through intervals, compute t = i × period_s and evaluate the exact solution from the original state. Output includes both endpoints. Sampling does not change the rate law or integrate the model numerically.

## Files and process behavior

Require an explicit, unused `--out` directory. Validate before reserving it. Use the [file contract](MODEL_CONTRACT.md#proposed-file-contract) for `scenario.json`, `trace.csv` and `run.json`, including the completion marker, precision, units, digests and partial results. A directory without a valid final manifest cannot establish a completed run.

| Exit | Status in JSON mode | Interpretation |
|---:|---|---|
| 0 | `valid` or `completed` | Validation or simulation succeeded |
| 2 | `invalid_input` | CLI usage, unsupported version, structure, unit or numeric input error |
| 3 | `io_error` | Missing file, permissions, existing output path or write failure |
| 4 | `simulation_error` | Model evaluation or numerical check failed |

For `completed` include the run ID and final record path. For a handled error include a stable error code and a message, plus the input field path when known. Treat any unexpected exit as failure. A later model reaching a valid physical cutoff should record a termination reason separately from process failure.

## Acceptance checks for the future binary

- Run both examples from an unrelated working directory using explicit paths, including a path with spaces. Verify the input files stay byte-identical.
- Change one rate to −1, omit a unit, duplicate a key and misspell a field in separate cases. Each must return 2. A second run targeting an existing directory must return 3 without changing its contents.
- Check 31 data rows, the initial values, final time, population balance and independently derived thermal values in the [worked cases](PROJECTS.md).
- Interrupt a run. A consumer must reject incomplete output even if a partial CSV parses.
- Verify that `--json` can be parsed without stripping log lines. Repeated deterministic inputs should agree numerically within a declared tolerance. Run IDs and metadata can differ.

## Later extensions

Start batch work by invoking `run` once per scenario with separate output paths. Add a native batch command only after measuring overhead. Replay and comparison commands should detect incompatible units, model versions and observation times before computing differences. Network models, adaptive sampling, controllers and measured inputs require separately versioned contracts.

## Research commands

**Future interface.** These commands describe a second phase after the basic runner. They operate on an explicit local workspace. They do not exist in the current Rust library. The example below assumes a future workspace already contains a reviewed report and a candidate answer. It is not a replay script for the documentation fixture.

```sh
harmony gaps list --workspace workspace --namespace research --json
harmony gaps explain research:HARMONY/GAP-0001 --workspace workspace
harmony gaps reproduce research:HARMONY/GAP-0001 --workspace workspace --out runs/reproduction-001
harmony gaps export research:HARMONY/GAP-0001 --workspace workspace --out workspace/outgoing/question-001
harmony gaps verify research:HARMONY/GAP-0001 --workspace workspace --proposal workspace/incoming/answer-001 --out runs/check-001
```

Use [qualified identities](RESEARCH_INTERFACE.md#identity). For example, `harmony gaps explain GAP-0001 --namespace research --project HARMONY --workspace workspace` explicitly sets the context for a local ID. An unqualified ID without both flags, conflicting flags or an ambiguous origin returns `invalid_input`. Only `list` may span multiple origins in a namespace. A review package remains local until separately authorized for transmission.

| Action | Required behavior |
|---|---|
| `list` | Show ID, origin, category, severity and current status derived from local evidence. Restrict results to the selected workspace. |
| `explain` | Show the affected decision, observed difference, comparator, alternatives, suggested recipient, missing artifacts and closure test. |
| `reproduce` | Verify digests and repeat the original comparison using an approved local model. Preserve the old run. Flag missing inputs or unsupported analytical procedures for manual review. |
| `export` | Create a new local package with the triaged snapshot, approved evidence, disclosure notes and a digest manifest. Never send it or open a remote issue. |
| `verify` | Evaluate a reviewed proposal against the original criterion and controls. Save a separate report with the comparison and its limits. Leave closure to an independent reviewer. |

Use the existing process error categories for invalid input, file errors and execution failure. A successful comparison command can report `supported`, `contradicted` or `inconclusive` as a separate assessment. An unresolved comparison must never become a positive decision solely because the process exited with zero. Unsupported evidence cannot silently trigger a different solver or download.

### Draft documents

| Snapshot | Schema | Scope |
|---|---|---|
| [Analytical question](spec/feedback/gap-0001.json) | [Gap schema](spec/feedback/gap-v1.schema.json) | A triaged, quantitative question with alternatives, local checks and a closure criterion |
| [Capability directory](spec/feedback/capabilities.json) | [Directory schema](spec/feedback/capabilities-v1.schema.json) | Local suggestions for expertise across the projects |

The [research interface](RESEARCH_INTERFACE.md) owns snapshot versions, protocol identity, local and external routing, disclosure and status transitions. A standalone snapshot cannot provide a full event history. Unknowns stay unknown. Unmatched records remain local. See the [validation gates](VALIDATION.md#research-record-checks) for checks beyond JSON structure.
