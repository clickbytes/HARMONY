# Why identical numbers can mean different things

[Explore the observations and sources](../evidence/G02.07/context.html) · [Run the adapter](../../adapters/matter/README.md) · [Independent checks](../../tests/matter/README.md) · [Inspect the results](../evidence/G02.07/audit.json)

The [MATTER proposal](https://github.com/clickbytes/MATTER/blob/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7/docs/SEMANTICS.md) describes a family of candidate semantics. This adapter implements a closed selection of records from three finite examples at that revision. The packet carries both source identity and knowledge context. It has no authority to alter the model registry.

## Temperature is more than a magnitude

In [Q-0006](../../adapters/matter/upstream/analysis/q0006/manifest.json), `2 TABS U F1` is an absolute temperature. `2 TDIF U F1` is an interval. Their values, unit tokens and frames match. Adding an interval to an absolute temperature gives an absolute temperature under the case rules. Adding two intervals gives an interval. The case refuses addition of two absolute values.

The distinction affects the [HARMONY thermal decoder](../../crates/harmony-knowledge/src/lib.rs). Its reference takes an absolute temperature and the computed ratio of energy to capacity supplies an interval. In the [separate SI control](../../tests/matter/temperature.rs), 2 K + 2 J / (2 J/K) yields exactly 3 K. The energy input refuses kelvin. MATTER specifies no mapping from U to K, so both thermal roles remain unbound. See [NIST SP 811 §8.5](https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-8) for the distinction between temperature and temperature differences.

All 42 operands returned with identical magnitude, type tag, unit and frame. On the host, MATTER's [reference function](../../adapters/matter/upstream/analysis/q0006/predict.py) reproduced all 21 [archived outcomes](../../adapters/matter/upstream/analysis/results/q0006.json). Five calls used the declared yard-to-foot factor of three. The speed quotient retained [6, 2]. The original outcome carries no speed unit field. Ten calls were correctly refused, including three missing frames, one unequal frame, four incompatible dimensions, one kind error and division by zero.

## What changes when a constraint is added?

[Q-0005](../../adapters/matter/upstream/analysis/q0005/manifest.json) specifies 18 possibilities for a single particle. Mass takes either 1 or 2 kg, speed takes 0, 1 or 2 m/s and charge takes −1, 0 or 1 elementary charges. In one fixed inertial frame, E = ½mv² in joules. An independent Python enumeration uses exact fractions.

| Observations in order, cumulative | States left | Charge in e | Mass in kg |
| --- | ---: | --- | --- |
| None | 18 | −1, 0 or 1 | 1 or 2 |
| Speed 2 m/s | 6 | −1, 0 or 1 | 1 or 2 |
| Energy 4 J | 3 | −1, 0 or 1 | 2 |
| Charge 0 e | 1 | Exactly 0 | 2 |
| Mass 1 kg | 0 | Contradiction | Contradiction |

In this model pressure is inapplicable. The unrecorded field is absent. Both keep their original labels throughout. All 30 [archived classifications](../../adapters/matter/upstream/analysis/results/q0005.json) and five counts returned unchanged. All 16 subset counts matched. Each of the 120 ordered prefixes matched the separately enumerated subset. The archive reports aggregate checks for permutations. It supplies no raw sequence of 120 classified states.

## When two records depend on the same evidence

[T50](../../adapters/matter/upstream/playground/lang/tasks/T50.json) supplies dependencies in slots d0 to d2. B uses A, so their common sources include A and X. C and D both use Y. The adapter returns the identities of the common sources, counting each node as its own ancestor. All six expected flags and all 64 ordered pairs matched a separate closure check. No recorded overlap establishes only that the supplied graph shows none. [PROV-DM §2.1.2](https://www.w3.org/TR/prov-dm/#section-derivation) gives broader context on derivation. This experiment makes no claim of PROV conformance or statistical independence.

## What travels and what stays behind

| Selection | Transferred information | Outside the interchange |
| --- | --- | --- |
| Q-0005 | Ordered observations, frame, counts, six labelled fields with rational candidate sets and unit metadata | Machine tables, programs, correlated world sets, intervals and likelihoods |
| Q-0006 | Case name, operation, two ordered operands with quantity kind, unit, frame and origin | Arbitrary conversion, new operations, measured errors and a general affine unit system |
| T50 | Source identities and labelled parent slots | Unreported ancestors, temporal provenance, confidence and independence weights |

Source files and their licences remain accessible by digest. Formatting and object key order may change. The local adapter checks complete content before exporting any selected records. A future record, even one that looks valid, requires separate review. The [protocol](../protocols/matter.md) records the source revision, original rules, control limits and correction to the preliminary description of the energy input.

All arithmetic, classification, source traversal and checks here run on the host. MATTER's archival results name core `5e6eeb9bd3b2f26028be299f1eb59fb1355a8975`. HARMONY executed no native MATTER instructions and ran no numerical time solver in this replay. The cases are synthetic. They do not measure a particle or establish a physical calibration.
