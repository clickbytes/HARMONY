# Which readings distinguish a clock defect?

[Interactive study](../../evidence/G10.05/clocks.html) · [Frozen protocol and references](protocol.md) · [Model record](../../../registry/experimental-models.json) · [All fits](../../evidence/G10.05/audit.json) · [Source cross-check](../../evidence/G10.05/archive.json)

A single clock cannot distinguish an altered coupling from a different common rate in this experiment. Two can. At strength 1/16, using probes 0 and 2, the best common rate at time 0.90 still misses at least one X probability by **0.01020331**. Even if both models allow 0.005 absolute error on every reading, their predictions cannot overlap at that time. The same test with a 0.01 allowance is unresolved throughout the grid.

## What changes physically?

Each run prepares a new copy of one probe at a time. Its two occupied basis states accrue phases under the specified diagonal Hamiltonian. This is exact two-state support in the 16-state system. Probe–probe interactions vanish there. They matter for a different coordinate transition. Let ω be the signed energy gap in the ordered subspace. The complex coherence is exp(−iωt)/2. The X and Y plus probabilities are (1 + cos ωt)/2 and (1 − sin ωt)/2. Z reads a population of 1/2 whatever the frequency. G10.01 supplies the preparation and projection spinors. Its SI drive catalog and discrete stepping are outside this calculation.

The standard source produces a common fractional rate of 1 − 0.7λ. Doubling just one coupling changes probe 0's rate to 1 − 1.4λ. All these rates are within the allowed range. One affected probe on its own can fit exactly. So can two unaffected probes together. Probe 0 plus another probe at positive time and λ gives two different rates. The injective X and Y responses on this short interval allow an ideal test. The Z measurement stays blind.

The code transports both endpoints, energies and projectors by the same permutation. Every physical reading survives all five descriptions. Relabeling the probe and then flipping a single coordinate instead changes the transition in 36 of 180 cases. It becomes a collective excitation. Doubling H at fixed positive time doubles the physical frequency. Doubling H **and** halving the time leaves every tested complex coherence and probability unchanged. This last operation is a reparameterization. It supplies no evidence for a new law of time.

## A bounded error test

For each time and selection, find the rate r in [0.90,1] minimizing the largest absolute probability residual d against the defect. Each signed residual decreases or is constant as r increases. At 0.90 each is nonnegative in exact arithmetic, and at 1 each is nonpositive. The maximum positive residual and the magnitude of the most negative residual balance at a minimum. Rust bisects this balance. Flat cases admit every rate, so the recorded witness is arbitrary there.

The independent Python calculation inverts each reading's tolerance interval to a possible interval of rates. A common fit exists exactly when those intervals intersect. For any one coordinate, two intervals of radius ε overlap for a center separation of at most 2ε. Thus a fit within 2ε permits compatible readings in every coordinate at once. The numerical test adds 2×10⁻¹² to this threshold and checks the same decision both ways. Errors are independent deterministic allowances. Counts describe enumerated designs, without statistical weights.

| Absolute error per model | Separated / 7,644 | Earliest time, all probes and XY at 1/64 | Same at 1/16 |
|---:|---:|---:|---:|
| 0 | 1,620 | 0.01 | 0.01 |
| 0.0001 | 1,480 | 0.06 | 0.02 |
| 0.001 | 697 | 0.71 | 0.15 |
| 0.005 | 8 | none | 0.89 |
| 0.01 | 0 | none | none |

At 0.005 all eight hits combine λ=1/16 with times 0.89 or 0.90, probes {0,2} or {0,1,2}, and X or XY. At 0.001, all probes with Y at 1/16 already separate at 0.15. X alone first separates at 0.37. The Y distance peaks at time 0.78 and then decreases. Waiting longer is not guaranteed to help.

The 18,180 Rust samples agree with the formulas to <9×10⁻¹⁶ in each tested observable. The 180 archived cases agree within 1.78×10⁻¹⁵ in signed frequencies, including the separately prepared coordinate controls. Those published results share the input design. Their reproduction is a compatibility check. No real clock, sampling distribution, external timing uncertainty or gravitational effect was tested. A useful follow-up would bound calibration uncertainty in each nominal gap, which can partially absorb the defect. Keep this constructed alternative disabled.

## Replay from the repository root

Use Rust 1.99 with the locked dependencies already cached and Python 3.14. The ordinary replay needs only Python's standard library. On Windows append .exe to the executable if needed. No checkout other than HARMONY is needed for the first four commands.

```sh
cargo test --manifest-path research/experiments/R-TIME/Cargo.toml --offline --locked
cargo test --manifest-path research/experiments/R-TIME/Cargo.toml --offline --locked --release
cargo build --manifest-path research/experiments/R-TIME/Cargo.toml --offline --locked --release
python -I -B research/experiments/R-TIME/audit.py research/experiments/R-TIME/target/release/harmony-clock
```

Append a trusted local time-matters checkout to the audit command to read the pinned CSV via Git. No network retrieval or partner code execution. The optional source check replaces the long panel array with a summary and the archive digest. The executable accepts only `--grid`. Run `python -I -B research/experiments/R-TIME/browser.py PATH_TO_CHROMEDRIVER` with local Selenium and compatible Chrome for the offline visualization. The chart embeds the audit panels. The browser test checks their equality, curve sizes, markers and displayed decisions. Keys are strength index, probe mask with bit i for probe i, and axes mask 1=X, 2=Y, 4=Z, 3=XY. Distances and witness rates are indexed by hundredths of model time. A null first tick means no separation.

### Pin regression

The first audit checked only the foreign CSV at replay time. It returned the same answer after the model source revision changed or a newline was added to the quantum implementation. [Reverse patch](../../evidence/G10.05/initial.diff) recovers that audit in a disposable copy. The revised audit checks 13 fixed local inputs and rejects one change to each before execution. The operating scope map is historical and can grow. The archived result and numerical gates did not change. Use a trusted audit and build the executable from the reviewed checkout. This test does not authenticate a user-supplied executable.
