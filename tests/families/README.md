# Two reference families

Open the [local review page](../../research/evidence/G03.04/families.html) or repeat the controls below. The [spring](../../knowledge/models/mechanics/README.md) has a time domain. The [circuit](../../knowledge/models/electrical/README.md) solves a static constraint. Both use a native Rust runner. A shared file envelope does not establish general model composition.

From the repository root with the locked crates already cached, run the following in PowerShell.

```powershell
$env:CARGO_BUILD_JOBS = "2"
$manifest = "tests/families/Cargo.toml"
cargo test --manifest-path $manifest --offline --locked
cargo test --manifest-path $manifest --offline --locked --release
cargo build --manifest-path $manifest --offline --locked --release
$exe = "tests/families/target/release/harmony-families.exe"
& $exe run knowledge/models/electrical/divider.json
python -B tests/families/audit.py $exe
python -B tests/families/candidate.py $exe
python -B tests/families/limits.py $exe
```

For Unix hosts omit the executable suffix and use the equivalent shell variables. The archived runs used Windows, Python 3.14, mpmath 1.3.0 and jsonschema 4.26.0. Enable assertions. Optionally run `python -B tests/families/browser.py PATH_TO_CHROMEDRIVER` with local Chrome and Selenium 4.45.0. It compares all archived UI selections against the audit at two widths.

- `run INPUT` emits one JSON trace including its input SHA-256. To capture it byte for byte, use a binary pipe or Python subprocess with a binary destination. `replay INPUT TRACE` recomputes and compares the entire byte sequence, including the final LF. Reuse the same executable and platform. This detects drift and grants no source authentication.
- `check CIRCUIT STATE` verifies an independent candidate supplied as the bare result.state object. It returns a checked state, candidate digest and residuals. Unknown fields, nonzero underflow, overflows and malformed candidates fail. A circuit request cannot prescribe its own solution.
- Input files are capped at 65536 bytes each and output at 2 MiB. Requests use bounded integer tokens. The schemas describe the mathematical integer ranges. The native reader additionally rejects noninteger spellings, unknown or duplicate keys and invalid context. Failures return exit 2. Validation happens before publication to stdout. Output is buffered, with no mid-run resume contract.

## Reading the evidence

[Audit](../../research/evidence/G03.04/audit.json) input hashes refer to sorted JSON bytes produced in the test runner. Each native run includes startup, computation, JSON serialization, process exit and pipe capture in wall_s. Operating system timings vary. The [command ledger](../../research/evidence/G03.04/checks.jsonl) also measures the independent Python work and controlled refusals.

For each spring case, the oracle computes every state at 75 decimal digits and independently unwraps the angle. Each samples_4hz row gives computed and analytical x in m, signed phase error in rad and signed relative energy drift, at successive quarter seconds starting at zero. Peak errors cover every native step. The deliberately fast clock resamples both exact x and v at 1.01 times the requested time. Energy is preserved while the physical clock fails. The [higher-frequency control](../../research/evidence/G03.04/limits.json) records an observed accuracy limit outside the two frozen examples. It has a separate replay script.

Circuit checks use exact fractions for series arithmetic, then compare the binary64 state to each rational value and test closure against zero. [Candidate controls](candidate.py) retain the correlated-error and underflow failures found during review. These synthetic development inputs cannot be treated as held-out H1 evidence.
