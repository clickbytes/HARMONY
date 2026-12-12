# G05.04 numerical and process checks

Use the [frozen environment](protocol.md) with mpmath 1.3.0 and the G06.01 reference executable. From the repository root, run the following.

```sh
cargo build --manifest-path knowledge/models/chemistry/Cargo.toml --offline --locked --release
python -I -B tests/external/test_adapter.py -v
python -I -B tests/external/precision.py
python -I -B tests/external/stability.py
python -B tests/external/audit.py knowledge/models/chemistry/target/release/harmony-chemistry.exe
```

[Audit](audit.py) constructs a fresh request, reads the external record, checks the hashes, starts a new worker for replay and compares 5,952 concentrations at 90 decimal digits. The uniform control also uses six separate invocations of the existing Rust isomer. The analytical and numerical branches share the assigned problem specification. They use different expressions for the starting cell averages and different time evolution methods. The [stability diagnostic](stability.py) inspects raw pre-guard trajectories and has no publishing role.

## A global inventory can conceal local errors

Both attempts used DOP853 at the original 10⁻¹² relative and 10⁻¹⁴ absolute tolerances. The first attempt failed at 16 diffusion cells. Across the 20 cases, five breached the 10⁻¹¹ mol/m³ cell-total limit and two also exceeded the 10⁻¹⁰ mol/m³ species limit. Across all cases the largest integrated inventory discrepancy was below 9.715e−17 mol in the first attempt and below 1.649e−16 mol in the second. Both are well below the 10⁻¹¹ mol limit.

The [second attempt](second-attempt.md) limits the fastest discrete mode's rate times the maximum step to one. All 20 bounded cases passed without changing the accuracy thresholds. The table shows maximum absolute errors in mol/m³ and right-hand-side evaluations per solve. No timing is inferred from these counts.

| Profile | Cells | First species | First cell total | First gate | Bounded species | Bounded cell total | Work |
|---|---:|---:|---:|---|---:|---:|---:|
| static | 4 | 3.120e-17 | 0.000e+0 | Pass | 3.120e-17 | 0.000e+0 | 110 → 110 |
| static | 8 | 8.871e-17 | 5.551e-17 | Pass | 8.871e-17 | 5.551e-17 | 110 → 110 |
| static | 16 | 3.571e-16 | 5.551e-17 | Pass | 3.571e-16 | 5.551e-17 | 110 → 110 |
| static | 32 | 8.102e-16 | 5.551e-17 | Pass | 8.102e-16 | 5.551e-17 | 110 → 110 |
| static | 64 | 1.522e-15 | 5.551e-17 | Pass | 1.522e-15 | 5.551e-17 | 110 → 110 |
| exchange | 4 | 4.460e-13 | 5.551e-17 | Pass | 4.460e-13 | 5.551e-17 | 62 → 62 |
| exchange | 8 | 4.460e-13 | 5.551e-17 | Pass | 4.460e-13 | 5.551e-17 | 62 → 62 |
| exchange | 16 | 4.460e-13 | 5.551e-17 | Pass | 4.460e-13 | 5.551e-17 | 62 → 62 |
| exchange | 32 | 4.460e-13 | 5.551e-17 | Pass | 4.460e-13 | 5.551e-17 | 62 → 62 |
| exchange | 64 | 4.460e-13 | 5.551e-17 | Pass | 4.460e-13 | 5.551e-17 | 62 → 62 |
| diffusion | 4 | 5.253e-14 | 2.220e-16 | Pass | 3.160e-14 | 1.110e-16 | 47 → 62 |
| diffusion | 8 | 8.312e-14 | 1.710e-14 | Pass | 2.605e-16 | 3.331e-16 | 47 → 101 |
| diffusion | 16 | 3.161e-9 | 1.216e-9 | Fail | 6.229e-16 | 5.551e-16 | 47 → 284 |
| diffusion | 32 | 5.071e-11 | 5.967e-11 | Fail | 8.102e-16 | 3.886e-16 | 248 → 1004 |
| diffusion | 64 | 1.152e-11 | 1.344e-11 | Fail | 1.522e-15 | 5.551e-16 | 704 → 3956 |
| coupled | 4 | 2.157e-13 | 2.776e-16 | Pass | 2.157e-13 | 2.776e-16 | 77 → 77 |
| coupled | 8 | 2.407e-13 | 2.220e-16 | Pass | 2.303e-15 | 2.776e-16 | 77 → 101 |
| coupled | 16 | 5.441e-13 | 1.966e-13 | Pass | 3.745e-16 | 4.996e-16 | 77 → 284 |
| coupled | 32 | 1.960e-7 | 2.214e-7 | Fail | 8.102e-16 | 3.886e-16 | 224 → 1016 |
| coupled | 64 | 1.269e-11 | 1.091e-11 | Fail | 1.522e-15 | 6.661e-16 | 944 → 3968 |

The [initial](../../research/evidence/G05.04/initial.json) and [bounded](../../research/evidence/G05.04/bounded.json) diagnostics retain raw result digests. The [first bounded audit](../../research/evidence/G05.04/audit.json) predates the precision fix. In a separate scratch copy use [before-precision.diff](../../research/evidence/G05.04/before-precision.diff) with `git apply --unidiff-zero` to restore that adapter. From there the [reverse patch](../../research/evidence/G05.04/initial.diff) recovers the first adapter and audit for use in a separate scratch copy. Verify applicability with `git apply --check --unidiff-zero research/evidence/G05.04/initial.diff`. The [final audit](../../research/evidence/G05.04/verified.json) contains run and replay times, output hashes, independent errors, the native comparator and the complete 16-cell coupled example. It took 16.925 s to obtain the 20 records and 16.963 s to replay them on the tested host. The 142,442 bytes from the first passes were reproduced exactly on replay. The 20 initial cases took 3,352 evaluations. The bounded cases took 11,713 plus an equal count for replay. These different accuracy outcomes preclude an equal-accuracy speedup claim.

The initial replay accepted a nonzero timestamp that rounded to zero and extra significant digits that rounded to 0.1. The [first diagnostic](../../research/evidence/G05.04/precision-initial.json) preserves both. [Corrected checks](../../research/evidence/G05.04/precision.json) refuse both and preserve equivalent decimals. The [final pre-guard diagnostic](../../research/evidence/G05.04/rechecked.json) and the bounded diagnostic match on all numerical result digests. Source changes intentionally invalidate earlier complete records. Use the final audit for replay.

[Process controls](test_adapter.py) exercise invalid documents, pins, simulated worker errors, modified records, the fixed invocation, CLI refusal with no partial output, a real timeout and recovery. Replay catches a balanced altered trajectory, changed work and a mismatched request even when all hashes are recomputed. The host checks assume a trusted installation. The measurements establish agreement for a sealed discrete chain. Spatial convergence, arbitrary boundary flux, stiff chemistry and other installations are untested here.
