# Validation and consistency checks

[Home](../README.md) · [Model contract](MODEL_CONTRACT.md) · [Research interface](RESEARCH_INTERFACE.md) · [Historical audit](AUDIT.md)

**Draft acceptance specification.** A passing check establishes only the property it tests. The controls below are development examples. Freeze evaluation cases and thresholds independently before making a research claim.

## What each check establishes

| Check | Evidence | What a failure means |
|---|---|---|
| Structure | Reader rejects malformed versions, duplicates, unknown fields and invalid types. | The document cannot be interpreted reliably. |
| Meaning | Units, identities, assumptions, metric, operator, information access and allowed preparations match the original protocol. | The proposed comparison answers a different question or is incomplete. |
| Arithmetic | Finite outputs, correct limits, independent component values, balances and event order. | Investigate the implementation or supported numeric range. |
| Resolution | Step refinement at a fixed partition, then a change of partition at matched observation times. | Separate integration error from information lost through aggregation. |
| Empirical comparison | Independent observations within the stated regime, with uncertainty, provenance and held-out groups. | The model may lack support in that regime. Keep competing explanations. |
| Resource use | Matched accuracy, input information, hardware and total cost including verification and failed attempts. | A speedup or budget claim remains unestablished. |
| Review | A separate reviewer can reproduce the evidence, inspect negative controls and identify the claim's limits. | No independent closure or transfer decision. |

Keep **execution status**, **comparison assessment** and **research disposition** in separate records. A successful process can show that a model fails. An invalid numerical result cannot establish an impossibility theorem.

## Numerical policy

Choose tolerances before evaluation. For a quantity q use a declared reference scale L in the same unit. One possible check is `|q − q_ref| ≤ atol + rtol × L`. Use an absolute allowance near zero and report how the scale was chosen. A tolerance relative to a large total can hide a lost small component. Check stocks, fluxes, balances and decision-relevant observables separately.

For the printed demo allow for nine-place decimal rounding. The maximum rounding error of a single correctly rounded decimal sample is half a unit in the last printed place, in addition to arithmetic error. Use unrounded states for internal checks. Never clip a negative stock or renormalize away a discrepancy without a separately documented model rule.

For stochastic laws freeze the random generator, streams, number of independent replicates, estimand and uncertainty rule. Test distributions or coverage. One replayed seed checks reproducibility only.

## Numerical regression cases

The [audit](AUDIT.md#counterexamples) records the first three failures at the [original baseline](../research/baseline.md). The [candidate repair](../research/protocols/exchange.md) must produce the stated answer within a justified tolerance or reject the unsupported domain explicitly. An accepted trajectory must never contain a nonfinite value.

| Input to `exchange(a,b,forward,reverse,seconds)` | Required check |
|---|---|
| `(f64::MAX,0,0,1,0.086)` | A stationary state stays finite and unchanged. |
| `(1e250,0,1e-200,1e200,1)` | Small B is approximately 10⁻¹⁵⁰. Detect underflow of the rate fraction. |
| `(1e300,0,1e-200,0,1e-200)` | Small B is approximately 10⁻¹⁰⁰. Detect underflow of rate times time. |
| `(1e300,0,1,0,800)` | Remaining A is approximately 3.66787 × 10⁻⁴⁸ mol. The exponential alone rounds to zero. |
| Valid zero duration or both rates zero | Preserve both amounts, including unequal stocks. |
| Initial state at equilibrium | Remain stationary over a range of times. Check the two components independently. |
| Two consecutive intervals with identical rates | Match one interval of the combined duration. |
| Exchange A and B and swap the rates | Exchange the output columns at each time. |
| Negative input, NaN, infinity, nonfinite sum, unsupported magnitude | Reject before reporting a valid trajectory. |

See the [working range](MODEL.md#rust-api), [stress tests](../tests/exchange_extremes.rs) and [Decimal comparison](../tools/check_exchange.py). Production support still requires independent review. A check for infinity alone misses three lost components.

## Coverage of the four research hypotheses

The [hypothesis definitions](../HYPOTHESIS.md) own the scientific questions. This matrix names the minimum checks to carry into a frozen study. None of these rows marks an accepted milestone.

| Hypothesis and case | Independent comparison | Important failure or control |
|---|---|---|
| H1 · closed pair | Exact exponential decay and a transformed thermal case | Two physical interpretations still count as one family. |
| H1 · transport | Three compartments with prescribed inflow, compare integrated boundary transfer and an independent trajectory | A duplicated internal transfer must break the expected balance. |
| H1 · oscillation | For x″ = −ω²x with x(0) = a, v(0) = 0 and ω > 0, compare x = a cos(ωt), v = −aω sin(ωt). | Check phase and energy over multiple periods. Constant energy can mask a timing error. |
| H1 · event queue | Enumerate the two simultaneous event orders in the [capacity-one example](SCOPE.md#evidence-required-for-a-general-purpose-claim). | Verify final count and rejected arrivals for each order. |
| H1 · electrical network | For an ideal source V and two positive series resistors, check I = V/(R₁ + R₂), both voltage drops and total dissipated power. | Reverse a sign as a negative control. This is separate from the AMPERES service comparison. |
| H2 · scale | Equal-rate reduction and unequal-rate hidden preparations | Check each observable, including a valid total and an excluded point prediction. |
| H3 · cost | Compare the adaptive procedure to a full reference and the best eligible fixed representation | Account for failed candidates, preparation and transfer costs at equal accuracy. |
| H4 · research feedback | Blinded or independently adjudicated outcomes on matched cases | Count unresolved assignments, duplicate referrals and false closures under the frozen rubric. |

## Research record checks

1. Validate document versions and structure. Check duplicate keys before parsing. Check unique project IDs independently of whole-object uniqueness.
2. Resolve identity using the [research interface](RESEARCH_INTERFACE.md#identity). Confirm the namespace, originating project and prior evidence. Do not mix examples with live counts.
3. Compare the quantitative record with the independently retained protocol. Require the same observable, unit, comparison direction, threshold, scope and preparations. A correct number in the wrong unit or a reversed operator must fail. Treat unknown data as unresolved.
4. Verify the proposed route, prior work and disclosure limits. Test an unmatched local question, an ambiguous ID, a duplicate adviser, a missing evidence digest and a restricted export.
5. Check every transition against the [lifecycle](RESEARCH_INTERFACE.md#lifecycle). A failed candidate without evidence for the original question goes back to triage. A supported exclusion can proceed to independent review.
6. Reproduce the original and control cases. Test a changed protocol, a failed replay and reopening after contrary evidence. Preserve the earlier records.

The [worked calculation](GAP_EXAMPLE.md#5-recheck-without-a-harmony-executable) tests one analytical fixture. The [schema checks](EXPERIMENTS.md) cover a subset of document constraints. Neither implements a general verifier.

## Distribution checks

The [package inspection](AUDIT.md#packaging-and-replay) identified local captures and a registry name collision. Before distribution, select a distinct package identity or an explicit private source, record the owner-approved license and metadata, and establish a reproducible repository revision. Define a package file allowlist or exclusions independently of Git ignore rules.

Run `cargo package --locked --offline --list` from a clean checkout. Inspect the complete list for captures, machine paths, credentials, unapproved data and unexpected dependencies. Test that the packaged source builds and that the published guides resolve inside it. A local dirty-tree listing is diagnostic only. This document does not authorize publishing.
