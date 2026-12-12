# One local external ODE reference

HARMONY owns `harmony.external.column/1`. Its purpose is to obtain a separately integrated reference for a finite set of sealed columns. The implementation is [adapter.py](adapter.py), with the installed SciPy DOP853 solver in a separate process. The [protocol](../../tests/external/protocol.md) specifies all 20 requests and exact environment pins. A [second attempt](../../tests/external/second-attempt.md) adds an internal step limit after five local balance failures.

From the repository root on the pinned Windows installation, run the supplied example and check the returned record. The example uses PowerShell and keeps the record in memory.

```powershell
$record = Get-Content -Raw -LiteralPath adapters/external/coupled.json | python -I -B adapters/external/adapter.py run
if ($LASTEXITCODE -eq 0) { $record | python -I -B adapters/external/adapter.py replay }
```

For direct use from a trusted local Python caller, `run(request_bytes)` and `replay(record_bytes)` return canonical UTF-8 bytes ending in LF. The CLI accepts the same documents on standard input. Command refusals exit 2 with a diagnostic on standard error and no accepted record. Record formatting can change between calls. Replay canonicalizes it, validates metadata and digests, invokes the solver again and compares the entire canonical record, including the reported evaluation count. A valid digest alone cannot establish that the solver produced the result.

## Request and result

The [example request](coupled.json) declares units, format, profile and cell count. The only grids are 4, 8, 16, 32 and 64 cells. The profiles are `static`, `exchange`, `diffusion` and `coupled`. Only exchange uses a spatially uniform preparation. All coefficients are assigned by the selected profile. Neither arbitrary equations nor file paths are supported. Extra fields, duplicate keys and incorrect types are refused.

The output includes the request, environment, solver settings, work count, concentrations and SHA-256 digests. Index `result.samples_mol_m3[time][species][cell]` using `settings.clock_s`, species P then Q and zero-based cells from left to right. The total volume is 1 m³. Each value is an average concentration in mol/m³. Multiplication by the cell volume 1/N m³ converts it to an amount. The record contains no measured species properties. See the [contract](../../docs/EXTERNAL_SOLVERS.md), [tests](../../tests/external/README.md) and [full 16-cell record under sample](../../research/evidence/G05.04/verified.json).

Other installations are outside the current pin. An unavailable or incompatible reference is an explicit limitation. The adapter does not install a solver, change any package or use a native fallback.
