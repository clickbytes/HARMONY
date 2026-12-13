# G06.02 reproducible checks

Use the [frozen protocol](../../research/benchmarks/diffusion/protocol.md), the cached Cargo dependencies, Python with mpmath 1.3.0 and the [pinned G05.04 installation](../../docs/EXTERNAL_SOLVERS.md). From the repository root, run the following.

```sh
cargo test --manifest-path knowledge/models/transport/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/models/transport/Cargo.toml --offline --locked --release
cargo build --manifest-path knowledge/models/transport/Cargo.toml --offline --locked --release
python -B tests/reaction_diffusion/audit.py knowledge/models/transport/target/release/harmony-transport.exe
python -B tests/reaction_diffusion/controls.py knowledge/models/transport/target/release/harmony-transport.exe
python -B tests/reaction_diffusion/extent.py knowledge/models/transport/target/release/harmony-transport.exe
```

The Rust library and JSON runner have no Python or external-solver dependency. A complete independent replay of the [stored audit](../../research/evidence/G06.02-supplement/verified.json) needs the pinned external process. Missing pins leave that comparison unavailable. The [process check](external.py) calls all 20 profiles and grids using the original G05.04 requests. It verifies the hashes of the corrected records in `verified.json` before using any concentrations.

## Separate errors

- [Oracle](oracle.py) computes the analytical discrete solution and continuum cell averages with 90 decimal digits. The Rust cosine averages use a midpoint cosine and sinc. The oracle integrates by endpoint sines. For the boundary problem it evaluates an antiderivative at both faces. For an impulse in the first cell, mode k has initial coefficient (2−δₖ₀) cos(kπ/(2N))/N. Its value at i includes the factor cos(kπ(i+1/2)/N) and the decay rate 4DN² sin²(kπ/(2N)). The discrete reference retains all N modes.
- [Audit](audit.py) checks seven saved times, local and total balances, separate species amounts, reaction extent, port signs, prescribed internal transfers, mass, reported work, integer plan coverage and process replay. The first step depends on the clock and is excluded from matched-time refinement. A common time grid compares integration with the finite chain first, followed by a spatial comparison at 800 steps/s. Bins always cover the same four quarters of the column.
- [Controls](controls.py) change or remove fields and entire rows. One alteration moves P between adjacent cells and updates their common face transfer to make the accounting agree. Only the independent spatial solution detects that constructed discrepancy. The [Rust guards](contract.rs) exercise invalid inputs, both port directions, the sealed impulse and the fast reaction.
- [Extent verification](extent.py) checks the finite-step conversion history of each reacting cell. Two opposite changes to adjacent extents and their common face can preserve every concentration and balance. The [supplemental calculation](../../research/benchmarks/diffusion/extent-check.md) catches both directions of this alteration. The [original audit](../../research/evidence/G06.02/audit.json) and [reverse patch](../../research/evidence/G06.02/original-audit.diff) preserve the earlier scope.
- For optional layout and value checks use `python -B tests/reaction_diffusion/browser.py PATH_TO_CHROMEDRIVER` with local Chrome, a compatible driver and Selenium. This tests each saved profile, time and inspected cell at desktop and mobile widths. The embedded values are checked against the audit.

The displayed errors are absolute. Relative refinement ratios use the unrounded maxima. The impulse changes its initial integrated amount when N changes because only the leftmost cell is filled. Compare each impulse with its own discrete initial condition. No continuum convergence is inferred from this profile.
