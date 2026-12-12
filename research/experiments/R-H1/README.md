# Running the H1 representation pilot

[Results](../../results/H1.md) · [Interactive comparison](../../evidence/G03.06/pilot.html) · [Frozen cases](corpus.json) · [Criteria](criteria.md) · [Complete raw comparison metrics](../../evidence/G03.06/comparison.json)

Use the repository root with a local Rust toolchain compatible with edition 2024, cached dependencies and Python with SciPy, NumPy and mpmath. The [criteria](criteria.md) record tested versions. This research executable accepts only a built-in identifier and an integer resolution level.

```powershell
cargo test --manifest-path research/experiments/R-H1/Cargo.toml --locked --offline
cargo build --manifest-path research/experiments/R-H1/Cargo.toml --locked --offline --release
$h1 = "research/experiments/R-H1/target/release/harmony-h1.exe"
& $h1 chain-reverse 2
& $h1 queue-burst 2
python -B research/experiments/R-H1/audit.py $h1
python -B research/experiments/R-H1/review_decimal.py $h1
```

On other platforms omit the executable suffix and use the local shell's invocation syntax. The candidate writes a single JSON record to stdout on success and a diagnostic on stderr with code 2 on refusal. Continuous models accept 0, 1 or 2. Level 2 is the primary comparison. The other models require 2. The audit writes one complete report. Inspect `all_checks`, individual statuses and reasons. A successful report-writing process can contain a negative result.

## How to read one trace

- `trace.layout` orders the names and units for the state, derived readings and checks. Each check has an absolute bound in the listed unit. State and derived vectors use that exact order.
- `trace.clock` gives ticks per second, the final tick and the stride between observations. Time in seconds equals tick divided by hz. The steady circuit has only tick zero. Each queue observation includes all changes at that tick.
- `trace.changes` gives the prior and next counter vector for each ordered event. A positive action requests a slot. A negative action releases it. A full slot records a rejection.
- `trace.work` counts rate evaluations, scalar solves, event transitions and projections. It excludes input parsing, allocation, serialization and audit work. Wall times in the [command ledger](../../evidence/G03.06/checks.jsonl) cover those costs in their respective commands.

The audit checks [63 frozen files](frozen.json). Run against the original experiment checkout. Any later change to a pinned input requires replaying the old revision or preregistering a new comparison. The [execution lock](freeze.md) distinguishes mutable historical records. The verified program and Python installation are trusted. Never pass an untrusted executable to the script. Its argument is the locally built program.

The offline HTML is a view of stored measurements. An optional check with Selenium, Chrome and a compatible installed ChromeDriver is available as `python -B research/experiments/R-H1/browser.py PATH_TO_CHROMEDRIVER`. Use a normal interpreter with assertions enabled. The browser test is separate from the scientific comparison.
