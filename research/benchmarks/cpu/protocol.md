# G11.01 · Parallel execution at identical accuracy

HARMONY main fce965cab8861d0ca140be7386310bdcd60b0995, tree a6d100e423c3f429a7995a9b207b8b06344fe4a9, graph 0.2-proposed. Local lease /root 2026-12-13 from 03:34 UTC to review or stop. Scope /root/review_scope, independent replay /root/review_numeric and implementation /root/review_baseline. Limit to research/benchmarks/cpu, backends/cpu and docs/PERFORMANCE.md plus map, evidence, review, progress, event and cockpit. No partner actions. Unlike G11.02 and G11.03 this task measures the baseline only.

## Question fixed before timing

How much end-to-end benefit survives process launch, serialization, pipe transfer, memory monitoring, ordering and complete-byte verification when parallelizing two accepted physical workflows? Ordinary CPU reference only. Reuse the Rust models and unchanged inputs. G03.05 informs the resource caps. G03.06 motivates fixed cases and method-independent checks. No new physics, external engine, algorithm search, pin update, device kernel, recommendation to buy hardware or assumption about a GPU. The current question needs direct model execution only, so no coordination or representation-search project is a dependency.

* Gravity runs all eight cases at 131072 steps per period twice around the analytical orbit. Spin runs the five drives and seven initial states for 32 ticks at 4096 steps per second. Fixed vector order. No caching results between launches. Use Rust binary64 release, locked offline, direct calls to the existing libraries. Exact replay against the two original executable outputs filtered to the qualified resolutions. Require those full source grids to reproduce the archived SHA-256. Do not compare speeds after any discrepancy. Verify every output byte for every measured run. Include a corrupted-byte control and wrong-worker and malformed-argument refusals.
* Keep the time evolution of each trajectory sequential. Distribute independent trajectories cyclically across 1, 2 and 4 computational workers. Use the calling thread for the single-worker case. Reassemble in fixed order. No data-dependent search. Leave affinity and clock control to the OS. Exercise each profile once as an unscored warm-up, then use six permutations twice for 12 paired blocks per workflow. Report all attempts, median, spread, paired speedup, wins, output size and peak working set. Record actual machine, precision, compiler, model errors, build and reference generation cost separately. Full scored time begins immediately before creating a fresh child process and ends after verification of exit code, output length, byte equality and SHA-256. Analyze each family separately. Require at least 10/12 paired wins and median paired ratio >1.05 to describe a local benefit. Describe all other comparisons as inconclusive. No assertion about different hardware, general scheduling or statistical significance.

## Measurement contract

Use Windows x86-64, Python 3.14 performance counter in ns and psutil. Record Rust and host metadata without personal identifiers. The initial workstation target is 16 cores, 128 GB host, RTX 3070 Ti nominal 8 GB. The present system reports i5-12600K with 10 physical cores and 16 logical processors. No GPU tests. Leave background load uncorrected and preserve outliers. No claimed clock or thermal controls.

On the first stdout byte the worker pool has joined and every serialized record exists. Read the OS child peak working set and current RSS then, with the remaining stream larger than the pipe buffer. This checkpoint includes computational allocations, and can miss later output-only peaks. Do not equate it with Python or full-tree memory. Record sampled process-tree peak separately via the command ledger. Use an untimed precomputed byte stream per family assembled from original outputs. Every measured process writes the same LF-terminated JSON records to a pipe. Reference preparation, compilation and the entire campaign are separate costs. No individual trajectory timings used as end-to-end results.

Use [Rust scoped threads](https://doc.rust-lang.org/std/thread/fn.scope.html), [Python performance counter](https://docs.python.org/3/library/time.html#time.perf_counter_ns), [psutil process memory](https://psutil.readthedocs.io/stable/) and [Windows process counters](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters). The two frozen model reviews below define physical errors and units. NOVA-X and MOSAIC are listed advisers for different execution choices. No adoption, reimplementation or upstream dependency is needed for this direct measurement.

Two build jobs, four compute workers maximum, 2 MiB per output batch, 256 MiB per child at the checkpoint and 10 s per measured launch. Limit to 120 s per logged command, target cumulative writer command cost ≤600 s, sampled process tree below 2 GiB. Keep cold build costs distinct from incremental builds. Stop on failed replay, unmeasurable costs, budget or review. Preserve failures and retain unchanged conditions if implementation corrections are needed. Produce runner, measurement/replay checks, frozen results and guidance.

## Input pins

LF SHA-256. Local scope map reflects the new entry. No runtime registry changes.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
a0bf1046902cc524ccee7a8643d626beca7fa17d9ce66908661d6a64738362f7  research/authority.json
ae0a681330231506acb348896bde153e251b3db539fe1f93ce35b0c508d9a648  research/reviews/G03.05.md
0fba088b40c0afce53bdc8bd7a284b9c87eef35d7ed6f5ca79cd3f3c9f436845  research/reviews/G03.06.md
acd4d5b993296d8480fb4f0095a521c0dbc3eb0713cbfc23f881b3f8a42ff16a  research/reviews/G09.03.md
1e169814af1ffd62ed6c1d5cc067bac9871cfb08ac491feeed9caac5588cd311  research/reviews/G10.01.md
9e9afbc6d69f5c9c6d9d3d316d4c1c667b10088f15b88389b0c5190dea4ab965  research/evidence/G09.03/audit.json
93644350680e4714b8fdc2cd8b6437871c1645e2081c87a01a10980420a3addd  research/evidence/G10.01/audit.json
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
c7c25cbd0bb9be2ff7922e93d6e8ec5b73e46150001f6ce24a628dbead3075e2  research/experiments/R-H1/criteria.md
02050b6e9ce47db6cc22c61fad87417077240d2f2912a09cb24c8ad40916f4b2  research/benchmarks/protocol.md
2da182552ad3046ddcdc766d52446f9256acc003c444a691101da83fe99c431e  knowledge/models/gravity/src/lib.rs
203a23aff9834e94345e41aa14e60f112d5424663873d5d0527cba35033d8a68  knowledge/models/gravity/src/main.rs
87b06c852bb148015d7308796dff505f0b52f0be9af9b22d1b87112613ca8ad3  knowledge/models/gravity/Cargo.toml
99ebde7cfff2f287937d6397a6d23dc8925900541081b883468bc4b680e05b27  knowledge/models/gravity/Cargo.lock
8ad8a134f64a5f34c9f12460a59347813b4db156bd35b9a42214b1e33b7f0367  knowledge/models/quantum/src/lib.rs
e7d4375bb554e5844e310299b7f19ab4e44c935285023c19bddd6ca6078e4eb0  knowledge/models/quantum/src/main.rs
0b9ad9b59cca47d9f3fb170f9bb746bd5a1805911e85e8dd59de201e8cea8b1e  knowledge/models/quantum/Cargo.toml
6ac7c3b9995ad9c7e330701a244a5d33bdf504ed2453b6950a7b1ca7d0edb5f4  knowledge/models/quantum/Cargo.lock
```
