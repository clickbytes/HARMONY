# CPU performance · two measured batches

**Four workers reduced end-to-end time for both tested batches.** Median paired speedup was 3.10× for the eight orbits and 1.20× for the 35 spin trajectories. A separate release build on the same host gave 3.10× and 1.29×. All 144 measured outputs and 12 warm-ups matched the corresponding reference bytes. The result supports parallel execution of these fixed batches on this host. It does not predict speedup within one trajectory.

[Protocol and source pins](../research/benchmarks/cpu/protocol.md) · [Run locally](../research/benchmarks/cpu/README.md) · [Raw trials](../research/evidence/G11.01/campaign.json) · [Independent replica](../research/evidence/G11.01/replica.json)

## Time and memory

Times in ms and child working set in MiB come from the original run. MAD is median absolute deviation from the median. Speedup is the median of twelve paired one-worker times divided by the corresponding treatment times. Each block contains every worker count once. All six orderings occur twice. The replica has its own one-worker baseline.

| Workload | Workers | Median ms | Range ms | MAD ms | Peak MiB | Speedup | Replica |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gravity | 1 | 98.411 | 97.978–100.715 | 0.305 | 4.63 | 1.000 | 1.000 |
| Gravity | 2 | 52.439 | 51.458–65.975 | 0.330 | 4.96 | 1.877 | 1.872 |
| Gravity | 4 | 31.823 | 31.360–37.610 | 0.448 | 5.37 | 3.097 | 3.096 |
| Spin | 1 | 5.674 | 5.360–6.499 | 0.179 | 4.14 | 1.000 | 1.000 |
| Spin | 2 | 4.984 | 4.577–5.293 | 0.173 | 4.54 | 1.135 | 1.164 |
| Spin | 4 | 4.585 | 4.158–5.296 | 0.330 | 4.74 | 1.200 | 1.293 |

Both parallel choices beat one worker in all 12 original pairs per workload. The independent replica repeated that result except for two-worker spin, which won 11/12. Each exceeded the predeclared 10-win and 1.05× limits. The comparisons are descriptive. No timing comparison with GPU, H3 selection or unrelated applications is supported.

## What was held constant

* [Gravity](../research/benchmarks/gravity/README.md) runs 2,097,152 steps across eight trajectories with 2,056 frames. A batch transfers 865,990 bytes. At 131,072 steps per period, maximum sampled position and velocity component errors were under 537 m and 0.0651 m/s. All eight met the original period and conservation limits.
* [Spin](../knowledge/models/quantum/README.md) runs 35 trajectories, each with 8,192 steps and 33 frames. A batch transfers 406,005 bytes. Maximum absolute probability error at 4,096 steps/s was 3.875×10⁻⁷, rounded. Same spinors, times and outputs in both builds.
* The original single-purpose grids are verified before selecting the rows. The [CPU runner](../backends/cpu/README.md) uses the same Rust libraries, binary64 calculations and sequential steps within each trajectory. Only the assignment of whole trajectories to workers changes. Output is ordered LF-delimited JSON. The one-worker batch is the timing baseline. The original CLI grid also contains coarser rows and supplies the correctness reference only.

## Accounting and limits

Windows 10.0.19044 AMD64, Intel Core i5-12600K, 10 physical cores, 16 logical processors in the available affinity mask, 137,186,381,824 bytes reported host RAM. The planning target remains 16 cores, 128 GB host and an RTX 3070 Ti with nominal 8 GB. No GPU capacity or throughput measurement. Rust 1.99.0, LLVM 23.1.1, x86_64-pc-windows-msvc, default release profile, Python 3.14.7 and psutil 7.2.2. OS scheduling, background activity, thermal state and frequency were uncontrolled.

The [cost ledger](../research/evidence/G11.01/checks.jsonl) records the first local debug test build at 6.188 s, first release test build at 8.542 s, then incremental release executable build at 0.580 s. Both reference binaries were already built. The campaign process took 3.052 s with a sampled tree peak of 43,757,568 bytes. Preparing the reference streams took 245.685 ms. Six warm-ups took 204.123 ms. The 72 scored launches took 2.415 s combined, including child startup, compute, serialization, pipe transfer, peak measurement, ordered comparison and SHA-256. They sent 45,791,820 output bytes. No tracing of internal cache or memory-bus traffic. Other time includes Python startup, metadata, negative controls and reporting. The independent campaign took 3.038 s including its own setup.

A single invocation allows at most four computation workers and 2 MiB serialized output. The benchmark checks a 256 MiB child working set ceiling when output begins and a 10 s elapsed limit on each completed trial. These are acceptance checks, not hard OS quotas. The Windows high-water mark was read after computation and serialization and can omit later allocations during final output. The outer command limit and sampled process-tree measurements are separate. No acceleration library is needed for either reference. Reconsider alternative backends only with matched accuracy, complete transfers and enough work to repay their startup cost.
