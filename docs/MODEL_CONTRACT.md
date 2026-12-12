# Executable model contract

[Home](../README.md) · [Notation](MATHEMATICAL_FOUNDATION.md) · [CLI](CLI.md) · [Validation](VALIDATION.md)

**Working closed-pair contract.** The [scalar function](MODEL.md), [strict Rust reader](../src/scenario.rs) and draft JSON schemas implement a bounded synthetic profile. More general composition, uncertainty and event models remain proposals. See the [experiment log](../research/iterations/2026-12-12.md) for what has actually been exercised.

## What a model must declare

| Responsibility | Information supplied by the model or adapter |
|---|---|
| Identity | Stable model ID and version, supported scenario format, law reference, implementation revision and dependencies |
| Scope | Intended regimes, validity limits, evidence and known counterexamples |
| State | Names, types, units, coordinate conventions, initial values, required memory and forbidden combinations |
| Interactions | Inputs and outputs, transfer directions, external reservoirs, law and permissible actions |
| Evolution | Supported solver, numerical domain, step or event rules, synchronization and a policy for coincident events |
| Observation | State visible to each observer, sampling rule, measurement noise and derived outputs |
| Verification | Required balances, reference trajectories, negative controls, tolerances and reasons to stop |
| Reproducibility | Parameter provenance, deterministic designation or random stream, resource accounting and replay procedure |

The adapter translates domain records and retains the mapping needed to interpret the output. The library evaluates a declared law on validated values. The runner owns sampling, checks and stopping. The CLI handles arguments, files and process status. A tool loading arbitrary user expressions is outside this contract.

## Closed-pair profile

The [scenario schema](spec/scenario-v1.schema.json) describes `harmony.scenario/1-draft` and `closed_pair/1`. Both [amount](spec/exchange.json) and [thermal](spec/thermal.json) inputs retain their original format. Each carries synthetic provenance, initial stocks in one common unit, first-order rates per second and an output clock. External observations, solver expressions, study metadata and missing data have no implicit defaults.

Use one UTF-8 object up to 65,536 bytes. Each nested record must also be an object. Accept each declared key exactly once after JSON escape decoding. Reject unknown or null fields. The byte limit, duplicate test, plain unsigned integer token for intervals, loss of a nonzero decimal to binary zero, overflowing sums and computed trajectory limits require checks beyond JSON Schema. Preserve the input bytes even if a different spelling gives the same number. Numeric inputs are rounded to binary64 for evaluation.

| Item | Rule |
|---|---|
| State order | A then B. Initial amounts are finite and nonnegative. |
| Units | Both in mol or both in J. The current Rust API documents mol. A future adapter must bind the unit to every output. |
| Rates | `a_to_b` and `b_to_a` in s⁻¹, finite, nonnegative and constant over the entire run |
| Time | Sample i at i × period_s, including i = 0 and i = intervals. Times are finite and strictly increasing. |
| Method | Evaluate the [analytical solution](MODEL.md) from the original initial state at each time. Sample density is independent of solver accuracy. |
| Invariants | Both stocks remain nonnegative and finite. Their sum remains the initial total within the approved tolerance. |
| Special cases | Zero time, zero total and two zero rates preserve the initial state. A stationary state requires no net change. |
| Completion | The last requested sample is written and verified. Exactly intervals + 1 data rows are present. |

The thermal consumer must archive heat capacities, conductance, reference temperature and the transformation between temperature and stock. Joules alone cannot recover temperature. The two examples represent the same mathematical family.

**Range check.** The reader preflights every requested sample with the [numerical policy](MODEL.md#rust-api). Each evaluation must return a supported stock pair. Any refusal invalidates the scenario before output reservation. This costs one additional pass over the schedule in constant working memory. The runner must repeat the check as it generates rows. See [G01.01 controls](../research/protocols/exchange.md).

## Execution order

1. Read the input bytes once, reject duplicate keys and validate the versioned structure. Check units, ranges, overflow, time ordering and the approved precision domain before reserving an output directory.
2. Resolve a built-in model ID. Refuse missing laws or unsupported versions. A missing parameter cannot silently become zero.
3. Reserve a new output directory, preserve the exact input snapshot and initialize model state. Validate the starting state before recording any successful sample.
4. Evaluate the requested states. Apply the [event and observation rules](INTERACTIONS.md#time-and-observation) only for models declaring those features. Check unrounded quantities before exposing a sample. Retain the last valid time on failure.
5. Write the trace, calculate its digest and finalize the manifest last. Never overwrite an earlier run. A missing or unreadable final record leaves the run incomplete.
6. Perform independent scientific comparison outside the runner. Preserve its own protocol and result. A comparison cannot rewrite the original run.

## File contract

The [CLI guide](CLI.md#files-and-process-behavior) defines commands and exit codes. The [status and error schema](spec/status-v1.schema.json) defines one stdout object in JSON mode. The [run schema](spec/run-v1.schema.json) distinguishes a completed manifest from a failed run after directory reservation. Structural success never substitutes for checking identity, bytes, schedule, units and arithmetic. Use [the fixtures](../tests/fixtures/) and [structural tests](../tools/test_contracts.py) together with the Rust tests.

| Field group | Required content |
|---|---|
| Identity | `format` = `harmony.run/1-draft`, `run_id`, `scenario_id`, `scenario_format`, `model`, `solver` and `status` |
| Environment | `command` as an argument list, `platform`, `executable_version`, `executable_sha256` and `randomness`, which is `none` for the pair |
| Inputs | `input_sha256` over the exact bytes in `scenario.json` and `unit` for both stocks |
| Completed output | `trace_sha256` over `trace.csv` bytes, `rows` excluding header, `last_valid_s`, `max_abs_balance_residual` and `balance_unit` |
| Failure after reservation | `error_code`, `message`, count of valid rows and `last_valid_s` or null before the first valid sample. Label partial data explicitly. |

Use lowercase hexadecimal SHA-256 digests. The trace is UTF-8 CSV with `seconds,a_mol,b_mol` or `seconds,a_J,b_J`. Serialize finite decimal numbers with enough precision to round-trip as f64. The fixed Cargo demonstration prints nine places and produces no manifest. Compare it with a rounding allowance.

A successful command reports a completed run only after finalization. Consumers verify status, scenario and executable identity, hashes, row count, header, times and units. Treat an unfinalized directory, partial trace or digest mismatch as unusable for a positive claim. Keep the executable or reproducible source snapshot and domain adapter evidence alongside the study.

## Extending the contract

A three-node flow network, oscillator, event queue or electrical network requires a new model ID and its own parameter schema. A change to shared field meanings requires a new format version. Keep old input bytes and replay with the corresponding reader. Record any migration separately.

For generality tests, freeze what adapters may do before evaluation. Translation, declared laws and domain checks belong in the adapter. Hiding an entire independent simulator in preprocessing invalidates a claim that the shared engine evolved that family. An external solver comparison remains useful if labelled as such.
