# CPU cost of two reviewed workflows

The closed-pair workbench took **137.85 ms** per submit and replay. The pooled history pipeline took **18.02 ms**, including the negative control. These are medians from 12 repetitions after two warm-ups on the recorded Windows host.

| Workflow | Measured stages, median ms | Peak sampled process-tree RSS |
| --- | --- | ---: |
| Closed-pair workbench | Template load 0.09, validate 33.79, run 47.73, verify 53.50 | 41.11 MiB |
| Pooled history | Produce 4.64, pipe and observe 3.36, refuse altered input 3.55 | 29.71 MiB |

The total includes Python orchestration, temporary file operations and validation around the subprocesses. Stage medians do not sum to the workflow median. Stage timings include process startup. Peak RSS includes the benchmark controller and can miss short-lived peaks. The workbench measurement exercises its actual session API and excludes Tk rendering and user input. The history test transfers 35,049 bytes through the CLI input and output path.

Each exchange run passed input verification and reproduced all 31 archived samples. Each history run matched both reviewed output digests and refused a tampered report with exit 2 and no observations. The G15.07 cases supply a separate record of input refusals before integration.

The workbench's repeated validation and verification account for much of the measured cost. These calls also enforce distinct checks on the original and the fresh run. The current benchmark supplies a baseline for a future design that preserves those checks. No alternative was measured.

The [raw trials](../benchmarks/engine/trials.jsonl) include environment and executable identities, timings and digests. The [frozen protocol](../iterations/2026-12-13-G15.08.md) defines the measurement boundaries. Reproduce on the same host with the pinned binaries, Python and psutil.

```powershell
python -I -B research/benchmarks/engine/profile.py target/release/harmony.exe applications/organization/compartment/target/release/harmony-compartment.exe
```
