# G04.03 · Distinguishability with delayed, restricted observations

## Reservation and decision

12 December 2026, 20:40 UTC. Codex (/root), single HARMONY writer. Clean main before local preflight `c3214edd5b998011cf97903d65c37c302af19e76`, tree `a31ee92fdeebb9551e121a8ec66b08d1e4c9ed4c`, graph 0.2-proposed. Stop at independent review, a blocker or 21:50 UTC. Scope is the observation crate, observability tests and research/uncertainty.md plus local protocols, evidence, ledger and handoff. No external writes or transmissions. No scientific claim ID. Do not preempt the G04.04 two-cell study.

Can a controller distinguish initial allocations using only a permitted history of amounts? Can a reviewer distinguish correlation from solver error or lack of information? GAP-0002 already shows that a measured total can hide a numerical error. Here even a mathematically exact total can hide a real difference in state. See the [mathematical foundation](../../docs/MATHEMATICAL_FOUNDATION.md), [clock rules](../../docs/INTERACTIONS.md#time-and-observation) and [validation guidance](../../docs/VALIDATION.md).

## Reuse and external inputs

Use the G03.02 Rust network at 32 steps/s. Run the independent G02.05 locked exchange endpoint as a cross-check. Do not alter the lock, extend its scope or feed assessor results into the controller. No additional dynamics or physical inputs are required. The G04.01 local diagnosis and earlier [registry](../gaps/README.md) remain unchanged. The observer produces a new restricted type. Existing network reports expose all stocks, transfers and source identity, which makes them unsuitable as controller inputs.

Inspected these local Git objects read-only on 12 December. The root trees have no evident license grant for copying source. Use methodological guidance only. No partner code executed, private data imported or physical conclusion adopted.

- [PRISM analytic rank checks](https://github.com/clickbytes/PRISM/blob/0e1f9429df6359a77e59238c7598cd3512f067af/research/R01-qcd/analytic.py) and [conditional covariance](https://github.com/clickbytes/PRISM/blob/0e1f9429df6359a77e59238c7598cd3512f067af/research/R02/compute_split_covariance.py) at `0e1f9429df6359a77e59238c7598cd3512f067af`. Keep observational equivalence distinct from the ability to identify parameters. Condition uncertainty propagation on explicit correlations.
- [ASAP holdout study](https://github.com/clickbytes/ASAP/blob/6d6c13436f10b9c886d2e9b2012d045adb5c9be1/analysis/nebulae/holdout.py) at `6d6c13436f10b9c886d2e9b2012d045adb5c9be1`. Freeze the acquisition schedule for every preparation. There is no policy tuning or astronomical data in this test.
- [TRUTH independent arithmetic](https://github.com/clickbytes/TRUTH/blob/fd136de73c56f5c652c0d8c9f3189bf4a91003b5/analysis/P-0029-independent-check.py) at `fd136de73c56f5c652c0d8c9f3189bf4a91003b5`. The local HEAD is newer. Git warned that some commit graph files could not be found but read the pinned objects. Use an external calculation on exported observations.
- [NIST Technical Note 1297, Appendix A, equation A-3](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty) consulted on 12 December 2026 gives the covariance terms for standard uncertainty. The frozen dependence on initial amounts is linear. No distribution or coverage interval is inferred.

## Frozen fixtures and gates

1. Start with the [synthetic pair](../../knowledge/models/networks/pair.json), first-order rates 0.15 and 0.05 per second, zero second edge and zero inflow. In mol use (1,0,0), (0,1,0) and (0.5,0.5,0). Keep the original as positive control. Use distinct private IDs. Compare A(t) = 0.25 + (A(0) − 0.25) exp(−0.2 t) and B = 1 − A, C = 0 independently at all 31 integer instants, time in seconds. Require maximum absolute stock error ≤ 5e−10 mol, balance ≤ 2e−12 mol. Check the original endpoint against the pinned exchange resolver at the same stock tolerance. Require analytic vs resolver error ≤ 1e−14 mol. These bounds concern the frozen examples only.
2. Acquire total at 0, 5, …, 30 s. The second policy adds A at 5, 10, …, 30 s. Each delivery takes exactly 2 s. A decision at integer time d from 0 to 32 s may use exactly the rows with sample time + 2 ≤ d. No fabricated zero at an absent channel or future sample. Use integer micromoles, rounding to nearest with ties to even after summation. The independent Decimal reference must agree exactly on every published digit for all fixtures. Check every decision time and both policies. The first six seconds through d = 6 inclusive have no released A. At d = 7 the A readings must distinguish all three preparations. Equal histories, no available history, different histories and incomparable protocols must be distinguishable outcomes.
3. Require byte-identical total-only messages for all three cases at any common deadline. Omit private names, paths, digests, counts of hidden samples, transfers, solver diagnostics and unreleased fields. Check identical visible prefixes with changed future rows. Check malformed cases, unknown policies and invalid clocks, with generic failure, exit 2 and empty stdout. The caller selecting a policy is trusted. The consumer receives only a restricted message. This is a data-flow test with an offline producer, excluding process isolation and timing side channels.
4. Aggregation order matters for a nonlinear detector. For a response max(0, x − 0.6 mol), pooling before response yields 0.4 mol on the equal split at t = 0. Applying it per cell first gives zero. The concentrated preparation gives 0.4 mol either way. Check an additive control and require agreement within 1e−14 mol of the expected values.
5. Keep numerical discrepancy, preparation parameter uncertainty, model-form limitations, boundary assumptions and measurement resolution separate. Quantization half-width is 0.5 micromol in the ideal rounding operation. For a separate synthetic sensitivity study use input standard uncertainties 0.003 and 0.004 mol and correlations −1, −0.5, 0, 0.5, 1 or unknown. Propagate for the conserved total and A at 5 s using the known rates. The total standard uncertainties for −1, 0 and 1 are 0.001, 0.005 and 0.007 mol. Unknown correlation with two active terms must remain unresolved. Include cancellation, invalid inputs and signs as controls. Compare to independent decimal covariance arithmetic within 1e−14 mol absolute. Do not combine bounds, assumptions, unknowns and standard deviations into a single error bar.
6. Deliver Rust library, offline CLI, paired tests, independent replay, uncertainty notes, evidence and independent review. Two Cargo jobs, CPU only, locked offline, 120 s and 2 GiB sampled process-tree memory per command. Preserve failures and fixed criteria. No empirical, universal observability, security or multi-model accuracy claim.

## Input snapshot

LF SHA-256 after the scoped map amendment. Its prior digest was `7ba99df7e685fd0a1b4b016d07ba0c29fc6e4e08faf77a8e51433b72893b5cc1`.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
ac8a6eddecb7ed0efaf177a2b8dcb442994c7333a1ff3b38ab2a832b6667d4d8  research/task-state.json
e2f113847d0f7b7784cff3b8888c2c2ff8b8f2ba236eeeb4deacde663079f8c4  research/authority.json
fce4fd6fe5f6be8a4316572bae132aa406c904610f1ec08293c0f5610afdd91e  research/reviews/G03.02.md
3be2c53183ab06affb7afba476f60d47ca6dfe49506e0dcc78636fe56ffb2568  research/reviews/G02.05.md
194ef6336d4d25fe122c946c071ab34c92d61c4d47504d89b80031d89dde1b2c  research/reviews/G04.01.md
9622c27c426a89a4df7226c9731a502042647f82cc91d33ead492dc775d9c35f  research/gaps/catalog.json
31973b4d3b4c8fda0ccff50574fdd772259557c7652fdfe266c2e19a9491850b  research/gaps/research/HARMONY/GAP-0002/events.jsonl
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
d007709b51686f82703944f6085f625a5fa75141c670657b5b746a9b95bec6bd  REFERENCES.md
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
9a8132236f50a55137f8048c3e1ead71329cc4c2f775b07355f28da04d3e4e11  knowledge/models/networks/pair.json
73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374  registry/models.lock.json
319e84b063ff27871a3092cfd9ad63412a1a2f76495364d2d22e3a487fc15d0f  crates/harmony-registry/src/lib.rs
eddc2392e50d9ddaf98ddda8cc26e33597e8d6b004d407d49a35a33e2c611c01  crates/harmony-registry/src/evaluate.rs
c537b3c6d6511e2d644d1f2f304bf6bb064b83f48ef85c38397bd46b1c114fae  crates/harmony-solvers/src/lib.rs
d6159de85b5622f2994ec380f00498291296e9dfd10504040ee602ca8e0ee218  crates/harmony-solvers/src/input.rs
5a93e6527fcd37eaeca9c057a7ae6afa08688270b9c348c82d1fcfe26e26a40d  crates/harmony-core/src/lib.rs
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
e1346ae371bce88ac32917225a22c1d217c0216b178361acc45ff0d9085ede01  tests/network/independent.py
```
