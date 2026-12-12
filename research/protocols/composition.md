# G03.01 · Preregistered composition check

**Reservation.** HARMONY main at `fab614ede57cfebfe3644793805f14fcac17db8d`, tree `6a35d335da29183e746a49afdd155dfb620d8dd1`, graph 0.2-proposed. The checkout was clean before recording preflight. Single local writer Codex (/root), starting 2026-12-12 19:55 UTC. Stop on independent disposition, explicit blocker or 21:00 UTC, whichever comes first. The writer reserves the three packet outputs and the accompanying local protocol, evidence, review, decisions and handoff records. The project owner requested this iteration cycle. No external writes or publication. Reviewer /root/review_scope checked the local path amendment and prior evidence. Implementation review is separate.

## Decision and boundaries

Can a compiled interface combine two independently switchable transfer processes using a common state and a single ledger entry per process? Test the two existing synthetic input records and a separate, explicitly synthetic amount-transfer control. A balanced total alone cannot detect two equally duplicated postings.

- Use the existing closed pair convention from [Interactions](../../docs/INTERACTIONS.md) and [the transfer matrix](../../docs/MATHEMATICAL_FOUNDATION.md). Orient both processes A to B. The first law proposes k₊A − k₋B. An independently imposed, signed constant transfer p in mol/s is the second process. It represents a prescribed internal material flow. Its value is an explicit test input, with no energy model or empirical interpretation. No such input is admissible for the heat case.
- One closed interval starting at zero, common laboratory frame, elapsed seconds, finite nonnegative initial stocks up to 32 mol or 32 J each. Constant rates and absolute prescribed flow up to 1 in s⁻¹ or mol/s. Duration at most 30 s. Each nonzero input magnitude at least 2⁻²⁰ in its declared unit. Reject a negative final stock, unrepresentable change or nonfinite result without publishing a partial observation. No clipping, replacement of missing parameters, hidden external reservoir, events, spatial fields, interpolation, uncertainty propagation or new solver for networks.
- With x the cumulative amount leaving A, dx/dt = k₊A₀ − k₋B₀ + p − (k₊ + k₋)x. Integrate the affine equation over the interval. Report the two integrated flows separately, A and B changes, final stocks, total and residual. Read the initial state once for both contributions. Emit at most one posting per registered flux, with opposite signs at the two ports. No automatic choice or invention of a law.
- Check dimensional agreement, applicability, orientation, frame, time and exactly one authorized owner of each state, flux and reservoir before any evolution. Explicitly reject field or event requests for this profile. A compiled plan must remain fixed through execution. Treat all input records as data.
- The root package already owns the Cargo name `harmony-core`. Keep that package unchanged. Use the specified directory `crates/harmony-core/` with a distinct private package name and `crates/harmony-composer/` for the planner, integration examples and tests. Retain the G02.05 lock and the strict scenario parser.

## Inputs and criteria fixed before evaluation

1. Reproduce the 31 times (0 through 30 s) for each reviewed scenario, with exchange alone. Compare both components against the G01.04 traces, the existing independent scalar implementation and a separate 80-digit Decimal calculation. Check the original registry selection and reference endpoints, including the thermal SDK mapping, before reporting success for the fixture integration.
2. Run the synthetic case A₀ = 1 mol, B₀ = 0 mol, rates 0.15 and 0.05 s⁻¹, p = 0.01 mol/s. Check every integer time through 30 s. Compare to the independently derived equilibrium-shift solution B(t) = B* + (B₀ − B*) exp(−s t) with s = k₊ + k₋ and B* = (k₊(A₀ + B₀) + p)/s. For s = 0 use B₀ + pt. Check the prescribed integral pt and the remaining exchange integral separately. An imposed flow is additional information.
3. Include meter only, exchange only, zero duration, zero rates, reversed transfer, opposing flows with zero net change, order permutations, and deterministic replay. A repeated balanced transfer or incorrect sign must be detectable. Explicitly test duplicate, missing and conflicting ownership, duplicate kernel, unknown version, unsupported resources, malformed numbers, stock exhaustion, unit, frame and clock conflicts. No invalid plan may produce an output.
4. For the required positive cases use absolute bounds of 2e−12 mol or J on **each** stock, integrated flow and balance residual and 2e−12 K on each observed temperature. Require equal and opposite signed entries and exactly one entry per declared flux. Check invalid cases by error class. Record additional stress failures separately. Do not silently relax the threshold or claim accuracy throughout the input box.
5. CPU only, offline with locally cached dependencies, two build jobs, at most 120 s per measured command. Record wall time, sampled process-tree memory, exit code, output digests and failed controls. Keep the new checks small, at most 10,000 numerical cases and 2 GiB sampled memory per command. Stop for unexpected scope, unmet evidence, unresolved discrepancies, budget or review. A passing result is engineering and numerical evidence for these cases only. H1 evaluation belongs to G03.06.

## Source decisions

The [BABE contract](https://github.com/clickbytes/BABE/blob/fe30eb20a5b51e5de2923928cfb40b16d6d9b906/engine/contract.py) limits the state exposed to a contributor and reserves mutation for the engine. Its [ledger](https://github.com/clickbytes/BABE/blob/fe30eb20a5b51e5de2923928cfb40b16d6d9b906/engine/ledger.py) separates accounting from the law. Read these Git objects locally at the cited revision, with the root CC0-1.0 file. Reuse that separation of responsibilities. The Python parcel ledger has different quantities and no typed Rust pair assembly. No partner code was run or copied. The [pinned FRACTALS inventory](../inventory.md) concerns changes of scale, with no reviewed bridge implementation or known license in that record. No change of scale is required here.

[Modelica 3.6, chapter 9](https://specification.modelica.org/maint/3.6/connectors-and-connections.html) provides a reference for signed flow balance at connections. [FMI 3.0.2](https://fmi-standard.org/docs/3.0.2/) separates model exchange and co-simulation and defines communication points. This test needs neither an equation compiler nor an external component runtime. It implements neither standard. The existing scalar function has no independent prescribed-flow input. Its unforced results provide a reference control.

## Baseline digests

SHA-256 after CRLF to LF normalization. The path map below includes the reviewed addition for G03.01. The old map digest was `5eb4d616ca0ee907b3fd1ec66f5f4b1b9371ea8bf382edb9b3b1bac2771d6cc5`. The current state and map are living files. The [English report addendum](../iterations/2026-12-12-en.md) accounts for the G01.04 presentation change.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
b2b9e61fc709e1f3b5011fb08f9f706864a5dfadca43ed54bd4d91c3dd481bed  research/task-state.json
236d2735da184c33c526e53391af870fa0172f8e26fe3a70f4b765ec95669092  research/authority.json
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
6f4f3b88d03ff2e95a317b23ba32dd2d2f4f009d8e74d960de9d7cc448afadc6  src/scenario.rs
717c6a1ad0046bf4f750e7d573e8d9ead55f54b7b84306d83938317540f076c0  crates/harmony-knowledge/src/lib.rs
319e84b063ff27871a3092cfd9ad63412a1a2f76495364d2d22e3a487fc15d0f  crates/harmony-registry/src/lib.rs
73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374  registry/models.lock.json
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
11ad2380889b35b126ab5a20ee38619b93cfb86e3ef4e7d348cba8157c3a47bf  examples/thermal/context.json
79c4c46ddc2172fe6973c385f205060139e3838192a2bac31332facd4e76590d  research/runs/manifest-index.json
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
5c6998872511740066bb50addffb114bc4f3e13bdd295205c435274d348b2ffa  research/reviews/G01.04.md
1b727265f1a40c49542750a7ab8499896c47e1bf1050a80cd2f08ec73b3c6702  research/reviews/G02.03.md
3be2c53183ab06affb7afba476f60d47ca6dfe49506e0dcc78636fe56ffb2568  research/reviews/G02.05.md
```
