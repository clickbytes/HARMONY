# Streaming exchange runner

HARMONY local CPU implementation, harmony-budget 0.1.0. [Frozen comparison](../../../research/benchmarks/protocol.md) · [Reproduction and controls](../../../tests/budgets/README.md) · [Measurements](../../../research/benchmarks/README.md)

## Two fixed workloads

The request selects an existing synthetic system by name. No file names, commands, solver plugins or fitted rates are read from the document. Laboratory time starts at zero. A and B have stocks 1 and 0 mol. One reversible interaction conserves their total. The absolute internal balance limit is 2e−12 mol.

| Workload | Horizon | Rates in s⁻¹ (forward, reverse) | Scope |
| --- | ---: | --- | --- |
| [pair](../../../research/benchmarks/pair.json) | 30 s | (0.15, 0.05) | [G03.02](../../../knowledge/models/networks/pair.json) restricted to the isolated pair |
| [switch](../../../research/benchmarks/switch.json) | 15 s | (0.15, 0.05), then (0.05, 0.15) at 7.5 s | [G03.03](../../../knowledge/models/queue/switch.json) without meter or cutoff |

Both call [the root analytical exchange law](../../../src/exchange.rs). The mapping is static. Changes to the source fixtures require fresh comparison and review. For a positive integral sample_ms dividing the horizon, emit rows from zero through the horizon. A switch between observations creates a separate physical step with no row. A switch coinciding with an observation creates one step and one row. The amount is continuous through that change.

- `anchored` evaluates at elapsed time from the current segment's initial state. The rate change stores a new anchor.
- `split` advances from the preceding state in two equal half intervals. Integer millisecond differences are divided by 2000 to obtain half durations in seconds. Repeated application accumulates rounding error even at fixed rates.

Both use binary64. The physical inputs are synthetic and exact by convention. [Numerical comparisons](../../../research/evidence/G03.05/benchmark.json) measure discrepancies on the tested grids. Physical measurement uncertainty is unknown.

## Commands and boundaries

`plan REQUEST` returns the required payload and limits. `run REQUEST DIRECTORY` requires an unused leaf below an existing parent. `verify REQUEST DIRECTORY` requires a retained original request and recomputes all numerical work. Each invocation has a separate budget. Keep the executable, request and JSON stdout, including refused attempts. An exit of 2 signals refusal or an output error. A crash or broken stdout can prevent delivery of the report. Inspect any existing directory with verify before using it. Never reuse that name for a retry.

The maximum request size is 4096 bytes. Only the exact version, workloads, methods and unsigned integer fields in the [example](../../../research/benchmarks/pair.json) are supported. A one-second pair plan uses 31 rows, 30 physical steps, 30 or 60 exchange calls and 660 trace bytes. A one-second switched plan uses 16 rows, 16 physical steps, 16 or 32 calls and 360 bytes. The step ending at the switch is counted even when it emits no sample.

| Limit | Meaning |
| --- | --- |
| state_bytes | 16 bytes for one physical stock vector |
| interactions | One reversible interaction |
| workspace_bytes | Persistent [Engine](src/engine.rs) object including plan, state, segment anchor, rates, counters, hash and row scratch. The state limit is included, not additive. |
| steps, evaluations | Physical step attempts and analytical call attempts, including work spent on a step that never produces a row |
| output_bytes | Binary trace including header and digest. The completion marker is empty. |
| wall_ms | Exclusive cooperative deadline from before reading the request through the final checkpoint after synchronization. A zero allowance always fails. |

The workspace check uses [size_of](https://doc.rust-lang.org/std/mem/fn.size_of.html). It excludes ephemeral calculation frames, input parsing, path handling, the verifier's short read buffer, file system data, process overhead and CLI reports. The independent evidence includes sampled process-tree memory. A memory cap on the whole process needs an external supervisor.

The [monotone clock](https://doc.rust-lang.org/std/time/struct.Instant.html) is checked before work and at operation boundaries. Individual calls and I/O can finish after the deadline. The final exclusive marker creation and JSON diagnostic delivery are outside the last deadline gate. Outer measurements include them. No forced interruption of an OS call, OS memory enforcement or crash-proof directory durability is promised.

## Artifact and failure semantics

The run reserves a fresh directory, creates trace.bin exclusively and writes the following in order.

1. Eight magic bytes `HARM035` and LF.
2. One little-endian 20-byte row per sample. Each has a u32 timestamp in ms, followed by f64 A and B in mol.
3. A raw 32-byte SHA-256 digest of the 32-byte raw request SHA-256 followed by the magic and all rows. Whitespace changes in the request matter.

The writer synchronizes trace.bin and checks elapsed time before exclusively creating the empty file complete. Replay requires both ordinary files, the expected lengths, exact byte regeneration and end of file. A digest alone cannot validate a trajectory. This checks local consistency with the trusted request and program. Anyone able to replace the entire record can regenerate an internally consistent package. No authenticity guarantee follows.

On a failed write, usage.trace_bytes counts the bytes actually accepted, including any fragment. On verification it counts matching chunks and verify_read_bytes counts actual trace reads including a mismatching chunk. usage.last_valid is the last fully written or matched sample, null before the first full row. It can lag internal steps. A partial trajectory carries no success status, even when every numerical row has been written.
