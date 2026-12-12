# R-H1 · Case and comparator freeze

12 December 2026 at 22:02 UTC, after the [engine boundary](engine-freeze.md) and before scientific execution. The [parent protocol](protocol.md) governs. HARMONY main `22420029a011c6ce71e35ffe694a1924f7cb1bca`. Eleven assignments from [corpus.json](corpus.json). No stochastic selection. All numbers there are exact synthetic integers. Convert milliscales by 1,000 and microscale by 1,000,000. Interpret the signed speed input as one-dimensional velocity. The labels ending in control and the two one-second queues reproduce six published development examples. All other inputs are additional within-class assignments selected after freezing the engine. All count. No unsupported case may disappear from the denominator. This deliberately open pilot does not establish blind transfer.

## Observations and pass limits

Laboratory frame with one shared time origin. For flows use levels 0, 1, 2 in order of increasing step rate. Levels 0 and 1 test refinement. Require the peak state error against the independent reference to shrink at least eightfold per halving while the preceding peak exceeds 1e−12. Use the maximum absolute stock error for exchange and transport, maximum absolute position error for oscillation. The primary numerical limits below apply at level 2 against **both** references. At every level require exact labels, units, clock, work counts, schedule, finite states, residuals recomputed within 2e−12 of their reported values in their units, and the specified invariant checks. Include both t = 0 and the endpoint. No clipping. Invariant and time checks are independent of agreement in one variable.

- **Exchange and transport.** Use 8, 16, 32 steps/s. Sample each second to 30 s. Each directed edge has net flux k₊x − k₋y in mol/s. Two stores are closed. For three stores add u(t) = u₀ + st at A. Keep each signed edge integral, the boundary integral when present, total stock and component and total residuals. Every sampled stock must be nonnegative. At all levels enforce 2e−12 mol absolute component, total and boundary balance. At the finest level permit 5e−10 mol per stock, transfer and total. Use mpmath at 70 or more decimal digits for closed-pair decay and the augmented three-store matrix exponential. Recover integrals independently from endpoints. Simpler scripts use scalar decay and [SciPy DOP853](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html) with direct integration of the flows, relative tolerance 1e−12 and absolute 1e−14. References must agree to 1e−11 mol.
- **Oscillation.** Use 32, 64, 128 steps/s. Sample every 0.125 s over 32 s. One undamped mass with x′ = v, v′ = −kx/m. [Analytical solution](https://www.feynmanlectures.caltech.edu/I_21.html) in high precision versus a simpler independent DOP853 integration at the settings above. Compare x, v and physical energy. Check unwrapped phase from (x, −v/ω) at the same times with ω = √(k/m). Require 2e−8 m, 3e−8 m/s, 1e−9 J and 1e−7 rad maximum absolute error respectively. Relative energy drift at most 5e−6 at every resolution and 4e−9 at the finest. References must agree within 1e−10 in each SI quantity and phase.
- **Circuit.** A positive two-resistor series loop, fixed ground and signed voltage V. Use a single static observation with level 2. Require current, two signed drops, two passive powers and signed source absorption. Compare to exact rational nodal balance and a simple direct [series solution](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel). Require 2e−12 absolute error in each quantity's SI unit, same for independent reference agreement, loop and power closure.
- **Queue.** Initially empty capacity one. Actions are (time in milliseconds, priority, signed code). +1 attempts admission, −1 departs an occupied slot. Record count of arrivals, rejected arrivals and successful departures separately. Reject an empty departure or a priority tie. Sample every 500 ms after all simultaneous events through the listed horizon. Level 2 only. Use a separate [Python priority scheduler](https://docs.python.org/3/library/sched.html) and a simpler direct chronological scan. Require exact integer identity for every sampled count, event key, order and both sides of each transition. Check arrivals = departures + rejections + occupancy. The two one-second controls must yield respectively (1, 0) and (0, 1) for final occupancy and rejections.

## Falsifiers and cost

Reject doubled transfer, a missing boundary input, velocity reversal at fixed energy, reversed source absorption and reordered simultaneous actions. Corrupt unit and work records as structural checks. Include CLI controls with unknown case and level, and tests for malformed structure, ambiguous ordering, invalid scalar relation, invariant failure and clock budget. Compare both independent references first. Never score a disagreement with a failed reference as physical evidence. Record high-precision and simpler reference durations, launch through output capture, bytes, full audit and build costs and source line counts. Include working-directory replay from two temporary folders, comparing raw bytes for every level. Hash the executable and all raw outputs. No hardware speed or superiority claim.

## Commands from the repository root

Use locked offline Cargo, Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1 and mpmath 1.3.0. No data downloads. Capture the audit JSON, including case-level failures. Distinct from comparison failure, an invalid probe can only produce an inconclusive finding until the instrument is independently checked. Do not repair the frozen candidate after seeing outcomes.

```powershell
cargo test --manifest-path research/experiments/R-H1/Cargo.toml --locked --offline
cargo build --manifest-path research/experiments/R-H1/Cargo.toml --locked --offline --release
python -B research/experiments/R-H1/audit.py research/experiments/R-H1/target/release/harmony-h1.exe
```

Source SHA-256 with LF endings. The remaining frozen fixtures are listed in the parent protocol.

```text
a2552ff45a9555f399ffab9622f6b48156bb0cd72c5f3ba0acc6078477e90680  research/experiments/R-H1/engine-freeze.md
4b9a2e5106a809348efc1d96dff1fe82a3005c580a2d92d3789d4a4335e1cc75  research/experiments/R-H1/corpus.json
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
2bffcceb3258e6ccaf94e27555cf6dd476dfb62fe6b72fd978bfe094bd74c6ec  knowledge/models/queue/arrival-first.json
a2fa63b6210017adb74e7869089ca406f12079cdf26a297f3d4283f5ff64ad06  knowledge/models/queue/departure-first.json
```
