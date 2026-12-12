# G02.07 · Can we preserve the meaning and source of a number?

## Reservation and boundary

12 December 2026 at 21:50 UTC. Codex (/root), sole HARMONY writer. Clean main `ed8c6d14b9455c62e56a2df6504ab5b725319f0d`, tree `3b593c6df0a2b6318f0af1fd9f488b9b180bbdad`, graph 0.2-proposed. /root/review_scope checked G02.05 and the exact local map amendment from `20e4ec3d95c6aa05014007ed271e7b39ece98604469f32f4792bfc607d0483f2`. Outputs are adapters/matter, tests/matter and research/interop/matter.md plus the protocol, preflight, evidence, status and handoff. Stop at independent review, a blocker or 23:00 UTC. CPU, offline, two Cargo jobs, 120 seconds and 2 GiB sampled tree RSS per command. Engineering only. No partner changes, claim decisions, registration, pin updates or publications.

## Source decisions

[MATTER at the existing REFERENCES pin](https://github.com/clickbytes/MATTER/tree/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7) is also the local source HEAD. Its [REL-CTX proposal](https://github.com/clickbytes/MATTER/blob/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7/docs/SEMANTICS.md) has no final grammar. Use actual finite cases. Source selection follows [HARMONY's contract](../../docs/KNOWLEDGE_CONTRACT.md). Retain CC0-1.0 originals with revision and blob hashes, excluding reviews. Compare host behavior with archived native observations for core revision `5e6eeb9bd3b2f26028be299f1eb59fb1355a8975`. No claim of re-executing the native virtual machine.

[NIST SP 811 §8.5](https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-8) distinguishes temperatures and intervals. The MATTER unit U is abstract. Reuse the archived arithmetic reference as trusted local application code for quantities. The existing HARMONY thermal decoder takes an explicit reference and excess, each in K. Check the semantic roles separately and refuse to infer a kelvin scale. [PROV-DM §2.1.2](https://www.w3.org/TR/prov-dm/#section-derivation) gives the motivation for preserving derivation edges. Use the actual T50 definition of overlap, without inferring independence from disjoint declared graphs.

### Correction before any evaluation, 21:51 UTC

The preceding source description mislabels the excess input. The [actual Rust signature](../../crates/harmony-knowledge/src/lib.rs) requires excess energy in J, heat capacity in J/K and a reference in K. The **quotient** is a temperature interval in K. Check the interval as the derived term only. Refuse an interval in the excess port. A separate SI control uses 2 J, 2 J/K and 2 K and must return exactly 3 K. Keep it independent of the abstract U inputs. No change to the cases or thresholds below. Original draft LF SHA-256 `0b10bf323f3739b7bf285af19bb8683a234745423796f330f4a860e999aec511`.

## Frozen tests

1. Transfer both operands in all 21 Q-0006 cases via named, typed, source-bound records. Round-trip native objects with zero field, type or value changes after JSON parsing. Require the exact 2 U absolute and 2 U difference in F1 to remain distinct even though both have numeric value 2. Compare all results or refusals with both the manifest and archived outcomes. Preserve numerator and denominator. Report yard-to-foot conversion explicitly. Refuse mismatched unit, context, role or source, unsupported tags, extra fields and non-integral or Boolean values. Missing and unequal frames must remain distinguishable.
2. Transfer the six query labels in all five canonical Q-0005 prefixes and recover identical native status strings. Independently enumerate the 18 declared worlds in Python with exact rational kinetic energy. The mass, speed, charge and energy units are kg, m/s, e and J in one specified inertial frame. Check each label, all 16 subset counts and all 120 permutation prefixes against the canonical subset interpretation. Test unknown charge, exact zero, inconsistency, inapplicable pressure and absent relation separately, even at zero worlds. No truth from inconsistency. Expose host enumeration, arithmetic and classification separately from archive reads.
3. Preserve all d0–d2 slots and identities in T50. Recover the exact node table and compare all six declared flags. Compare all ordered pairs to a separate closure method. Include self, direct derivation, a common ancestor, indirect ancestry, missing references, malformed entries and cycles. Reject cycles in this bounded provenance profile. No extension to physical interaction graphs.
4. Only immutable source data and reviewed code participate. Never evaluate or import from submitted records. Reject duplicate keys, changing a source, ambiguous value types, mixed origins and malformed or oversized submissions. No ingestion of arbitrary files. State formatting losses, unsupported fields and costs, and retain failed controls. No unmeasured uncertainty, external solver or empirical inference may be attributed to MATTER.

## Input hashes

LF SHA-256 in HARMONY.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
6b3cb7691916ba6bdc0bf0f2bf39f9cb4f4c0ddcace575606292a1239ec5d3c2  research/task-state.json
77ac25a4218886663aa743c09416b18c18c892493546285b2ec8c63405b6314e  research/authority.json
3be2c53183ab06affb7afba476f60d47ca6dfe49506e0dcc78636fe56ffb2568  research/reviews/G02.05.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374  registry/models.lock.json
d007709b51686f82703944f6085f625a5fa75141c670657b5b746a9b95bec6bd  REFERENCES.md
717c6a1ad0046bf4f750e7d573e8d9ead55f54b7b84306d83938317540f076c0  crates/harmony-knowledge/src/lib.rs
```

SHA-256 of Git blob contents in MATTER, `4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7`. Includes the alternative sources inspected for scope.

```text
d816f976c7363bf5a1db364c57b322d655017588abf79d72ac1b047132f71774  AGENTS.md
8602ccddead5a4c6a968e354a21a5dad397bb9318242c01d04bc88aa3e54aab4  build/BRIEF.md
ee2e72a9d0e0bea8d7be8d099621752cd20dab34ecab790fcd751a64ff49c209  README.md
8372fa7edcbba9c1bf8896222e8be3c8461cadd599dbdffd0ecd2658a133c3f0  HYPOTHESIS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  LICENSE
f38d16b2b29a7be8d66a7ccd046ede461295fab9d4582797604f8b6a7e63c7ca  REUSE.toml
6f4b446231726798da8bd5668252fd80c2296faa9ac1e60210210bc38520942d  docs/SEMANTICS.md
9be4bcd94aa3e1f9d53131911099a8760b1641380d3426dea6bc0486805f762d  docs/AGENT_HANDOFF.md
7dc1e423f19bd10703ada28699a12905491af10fa29da4decc5b180f1c49ab40  analysis/README.md
ec83d2a758408cd67f3cec250c9d8f66b2e526153bf715f6fed2f44e0820f518  vocabularies/README.md
f858388f952f12b3e0ec01e08e1f77f7d1c4651eefc4630cf7314bf68ad73525  playground/lang/tasks/INDEX.md
b1c2d4d6fcae499002f92ae2b2b812e08b0df9b94e138d99353cfcd2bf0545d0  docs/MODULE_CALL.md
a5f638f8987be56e2e8aa6553dea987b2ff39cb4b6a73f36ee15836e97128664  docs/PHYSICS.md
2744492e7b77635879251c02b4b7f9c5ddcf3f0062a601dae8361efdeaf9e326  analysis/q0029/manifest.json
43db410d84120a836040db7656dd92399d243416a9f194e7076ff1393c0c6b9e  analysis/q0029/predict.py
46b88abc6b1752730fb8ecfaa132df06c4983c94c548900a9bb4bfe191d01f4f  playground/frames.py
8674bd2cd6fa59b3228aef640f3c541d8b103d8c46d937c0326a96771e66d86f  vocabularies/physics.toml
943bcf443bd358e36f9b7204a3fd38b6a809122c307beb035f318c5538f68911  analysis/lib/hostwork.py
30ce011f7ad5914a0e17bbf48d33e14b2cd157b9bef4bf662d698990242c58b9  analysis/q0006/manifest.json
5b68ab332bae30ec539177dcb94f1a063c66af9dd528969f22b9eb503763384f  analysis/q0024/manifest.json
fa18c5f11d72612167df9baf670c11debe361bc77cbb9c8d5ee48e7fd58cddb0  analysis/q0033/manifest.json
435b94ec1adc6d7e4f75cefe92f0989ec0db7415037fc3cca57c26dc96f5187e  playground/lang/tasks/T50.json
fb2848be949ac7deeb2eaaa5278fcf405c0dd7985f217330074e98727603359d  playground/lang/tasks/T49.json
5480873226064e0d8ee6ae92c842339f551394260c46d7cc3c7c76e5743def31  playground/lang/tasks/T51.json
5ee1c68a2d7dd67b88ec1d206be46864090613d739b6f5c12c8a7f497345cfba  playground/lang/tasks/X3.json
bdefc4cad259336efce071b3655a755658103cedab5210711dc877e1ecb164c1  playground/lang/tasks/T50.md
0ee7497aa5944a7fe050fb4a921eec5aa51fda515b2d1676de7c5ffd81ead5af  vocabularies/frames.toml
8ea2b695631d1553f2ee950ea2d4b2cd232e1a091a93932e6cb378fae04cd19b  analysis/q0005/manifest.json
2624385c5175fa9d2bf14f72b62dda2666a7ac08d3dbcbfcf450d7d887c7824a  analysis/results/q0005.json
a580ff586a76008e7eda22aed2553ba60212fcdf33879518c455025a3f3ab4b6  analysis/results/q0006.json
85131f0ff6a356bb47e501912103917d02a0c75553c67e212a5ee1f4acab8d7f  analysis/q0006/run.py
77ecb9ec260014f8b14c597aa5b9452b2997ded66b301a4f94fa27b939ccec11  analysis/q0006/predict.py
```
