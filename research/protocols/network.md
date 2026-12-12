# G03.02 · Conservative continuous network

## Reservation and decision

12 December 2026, 20:09 UTC. Codex (/root) is the only HARMONY writer. Stop at independent review, a blocker or 21:15 UTC. Clean main baseline `563a5bc0b943f97bd6632df4d21c3ec3da9e6932`, tree `57f9cfc6050f58acf096c3c7b4754508ecdc4318`, graph 0.2-proposed. Work is confined to the declared knowledge, solver and test paths plus their local evidence, accounting and handoff. No external writes. /root/review_scope confirmed the map change and predecessor. The previous map digest at the Git base was `236d2735da184c33c526e53391af870fa0172f8e26fe3a70f4b765ec95669092`.

**Question.** Does one signed transfer matrix maintain the correct individual stocks, cumulative internal flows and independently measured boundary balance over 30 s with a changing input? Is the two-store analytical solution recovered when the third store and inflow are disconnected?

## Sources and controls

Use the [signed balance](../../docs/MATHEMATICAL_FOUNDATION.md#evolution-and-balances), [shared state rule](../../docs/INTERACTIONS.md), [G03.01 interface](../../crates/harmony-core/src/lib.rs) and original [Rust pair](../../src/exchange.rs). The [G03.01 source review](composition.md#source-decisions) inspected BABE `fe30eb20a5b51e5de2923928cfb40b16d6d9b906` for separation of contributions and accounting. Keep its ownership principle. No parcel model or new partner study is needed for this linear system. The G00.03 inventory has no reviewed network solver. The local Cargo cache search found no ode_solvers, differential-equations or diffsol sources. This only describes this cache.

Before adopting a Rust integration method, compare an existing ODE library with an independent reference. Use [SciPy solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html) with DOP853, rtol 1e−12 and atol 1e−14, and a separate augmented matrix exponential with mpmath at 70 digits. Use decimal input spellings for the latter. The Python toolchain available at baseline has SciPy 1.18.1, NumPy 2.5.4 and mpmath 1.3.0. These are comparison tools only. No package is downloaded or redistributed. Installed SciPy ivp.py and rk.py raw SHA-256 are `27b55eb57d7eb31685f884e9a5496954e285ac5d1f0d5018e0d84c750ab2a1ca` and `54fb9365032395cd9c087df03b386972c6084108e1371b803d658ae97e171540`.

- Synthetic, isothermal accounting of a single conserved quantity in mol, uniform compartments, fixed laboratory frame and seconds. Use first-order edges A ⇌ B and B ⇌ C. Columns of the internal transfer matrix are (−1, +1, 0) and (0, −1, +1). Each edge uses the same stage state. Outside inflow enters A once. No external outflow or hidden source. No inference about volume, concentration, empirical rate constants or general reaction stoichiometry.
- The [ramp](../../knowledge/models/networks/ramp.json) starts at (1, 0, 0) mol, with rates (0.15, 0.05, 0.12, 0.03) s⁻¹ in AB, BA, BC, CB order. Input u(t) = 0.01 + 0.001 t in mol/s for t in seconds. The analytical integral is 0.01 t + 0.0005 t² mol. It gives 0.75 mol through the boundary by 30 s and 1.75 mol in the network. The [pair control](../../knowledge/models/networks/pair.json) disables both BC rates and the external inflow. Preserve the A and B initial stocks and rates from the original exchange example.
- Observe each integer second from zero through 30. Report unrounded A, B, C, accumulated signed transfers AB and BC, boundary input, total and residual in mol. Independently infer integrated AB from A₀ + ∫u − A and BC from C − C₀. Treat any unavailable or failed reference as a blocker for the corresponding comparison.

## Acceptance fixed before comparison

1. Require both reference trajectories to agree within 1e−11 mol on every stock and integrated flow, and the isolated pair to agree with the analytical solution. Stop before choosing the local method if the references disagree.
2. Test the CPU implementation at 1, 2, 4, 8, 16 and 32 uniform steps per second. Fixed observation times must not change. At the finest step require maximum absolute error ≤ 5e−10 mol per stock and per internal transfer against **both** references, and against the analytical pair for that control. Require at least 8× improvement in maximum stock error at each halving until below 1e−12 mol. Report the full curve and actual evaluation count. No speed claim against another method.
3. At every tested resolution require finite nonnegative stocks, boundary integral and balance each within 2e−12 mol of the independent analytical value or zero residual. Check the individual component ledger. No clipping. A reversed entry in the matrix must fail conservation. Reversing both ends preserves the total and must still fail orientation or the component comparison. Test a reversed or doubled recorded transfer and missing inflow. Reject incompatible IDs, units, invalid or ambiguous fields and settings outside the declared numerical domain.
4. The typed profile uses exactly three stores, 0–32 mol per initial stock, rates in [0, 0.25] s⁻¹, inflow in [0, 0.1] mol/s at both endpoints and absolute slope ≤ 0.001 mol/s². Nonzero initial stocks, rate and forcing coefficients must have magnitude at least 2⁻²⁰ in their own units. One 30 s run per request, only the six named resolutions. Numerical checks apply to these frozen inputs. They give no relative guarantee near zero or evidence of applicability to a physical device.
5. Produce versioned model input and schema, Rust reference implementation, positive and negative tests, independent replay and a readable offline result for the fixtures. Allow at most 120 s and 2 GiB sampled process-tree memory per measured command, two Cargo jobs, offline cached dependencies, CPU only, one BLAS thread for comparisons. Record failures, hashes, costs, review and limitations. Leave graph and upstream pins unchanged. No general solver or H1 acceptance.

## Frozen input hashes

SHA-256 with CRLF normalized to LF, after the local scope amendment and before running the comparisons.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
28dcc6b6ab6b261040e353049ab2bfbb44647f4f156a9302d9804f0c80df1b78  research/task-state.json
0a01df225966afda8fa2a5545a8a1ec264245d7ed3179aa8afff7c893999ee04  research/authority.json
99855bb55f6378a66cc93900e0c0b475872b15f2f3b38068d7db5f684ae0c41c  research/reviews/G03.01.md
5a93e6527fcd37eaeca9c057a7ae6afa08688270b9c348c82d1fcfe26e26a40d  crates/harmony-core/src/lib.rs
23a8635633a81ffc817fe2def8892e1816e6f6b7f95b3169312fd3e955e677bc  crates/harmony-composer/src/evolution.rs
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
fa5fd8176d73e7c1bbafaaea9aa4311a64233548c2f8ae4ecf82a2cf06fff634  knowledge/models/networks/ramp.json
9a8132236f50a55137f8048c3e1ead71329cc4c2f775b07355f28da04d3e4e11  knowledge/models/networks/pair.json
```
