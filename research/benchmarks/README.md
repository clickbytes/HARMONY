# What does one extra observation cost?

[Runner and failure semantics](../../crates/harmony-runtime/budget/README.md) · [Protocol](protocol.md) · [Reproduce](../../tests/budgets/README.md) · [Raw timings](../evidence/G03.05/benchmark.json) · [Refusal controls](../evidence/G03.05/controls.json)

## The same two quantities at the same times

Both methods observe A and B in mol at one-second intervals. The anchored method evaluates the current interval from its initial condition. The split method takes two half steps from the previous result. The switched experiment changes the direction of the stronger rate at 7.5 s. This adds work between the 7 s and 8 s observations. A solver counting just sample intervals would under-budget that case.

| Workload | Method | Steps | Calls | Rows | Trace bytes | Peak stock error, mol | Total ms, median of three |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pair | Anchored | 30 | 30 | 31 | 660 | 1.72718e−16 | 15.762 |
| Pair | Split | 30 | 60 | 31 | 660 | 8.51968e−16 | 14.180 |
| Switch | Anchored | 16 | 16 | 16 | 360 | 1.27440e−16 | 14.229 |
| Switch | Split | 16 | 32 | 16 | 360 | 8.34785e−16 | 14.327 |

Calls and steps count one production pass. Verification repeats them. Each trial includes request preparation and conversion, fixed method choice, planning, launch, simulation, I/O, full replay, independent decoding and 80-digit checks. Internal elapsed times are nested in process wall times. Trial totals ranged from 13.702 to 43.523 ms. Three repeats and the substantial common overhead do not support a speed ranking.

The independent [network](../../knowledge/models/networks/README.md) at 32 steps/s used 3,840 stage evaluations. The [event model](../../knowledge/models/queue/README.md) used 16 interval solves. Peak deviations from Decimal were 3.527e−12 and 9.423e−17 mol or less. Preparing and checking these two references took 5.400 and 5.320 ms once per benchmark batch. Their internal operation counts describe different algorithms.

## Sampling, cumulative error and limits

A 1 ms interval raises the pair to 30,001 output rows and 600,060 bytes. The persistent execution object remained 408 bytes on this build. The split trajectory took 60,000 calls and had 2.19042e−13 mol peak stock error. The anchored result used 30,000 calls and had 1.90524e−16 mol peak error. More frequent observations change rounding in the split method because each observation restarts evolution. Anchoring preserves the calculation at common timestamps. This is a numerical effect in a synthetic linear model.

Across all one-second and additional dense and aligned cases, the benchmark process from executable hashing through numerical checks took 4.809 s. The [command ledger](../evidence/G03.05/checks.jsonl) also records builds and outer process-tree samples. These counters do not measure total OS memory allocation.

The archived CLI control batch includes 16 successful actions and 205 expected refusals. Failed child processes cost 627.922 ms in aggregate. Its 1 ms wall allowance stopped production after 205 complete samples at physical time 204 ms, having written 4108 bytes. The completion marker was absent and replay failed. Earlier and later runs can stop at different rows. A cooperative check cannot interrupt a blocking OS call.

No adaptive choice, backend comparison, performance hypothesis or empirical claim follows from these trials. Later work on selection should account for failed candidates, compare at a fixed observable and separate solver time from output and validation costs.
