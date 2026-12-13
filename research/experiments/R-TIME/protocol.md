# G10.05 · Distinguishing three clock readings at finite precision

Lease /root 2026-12-13 from 03:07 UTC until review or stop. HARMONY main 39996b59e419cf3195a699107f769752202c76f2, tree 893a1602ac8f224dc5a74ee222bc86b020b271a7, graph 0.2-proposed. Map review /root/review_scope, numerical review /root/review_numeric and baseline /root/review_baseline. Limit to research/experiments/R-TIME and registry/experimental-models.json plus evidence, map, review, iteration, progress, event and cockpit. Reuse G10.01 spinors and G10.03's explicit separation of alternatives. No partner actions, external time standard, default change or extension to relativity.

## Freeze before local evaluation

Can an observer distinguish one deliberately changed source coupling from **any** common calibrated rate in [0.90,1] at one given sampling time? Compare identical nominal gaps, preparations, couplings except that one entry, measurement axes and time grid. First match the full fixed Hamiltonian cases. Then allow a nuisance rate in the common comparator only. This asks a harder question than distinguishing fully specified frequencies. An independent clock, several times jointly or freely uncertain nominal gaps would pose different questions.

* [time-matters D5-013](https://github.com/clickbytes/time-matters/tree/d5a13735bbb0a6959e480645c4eba931214e0908/directions/d5-subsystems/clock-agreement), CC0. Reuse the full quantum input design and compare to its 180 published cases. Results seen in advance. [D5-012](https://github.com/clickbytes/time-matters/blob/d5a13735bbb0a6959e480645c4eba931214e0908/proofs/D5-012.md) concerns equal fractional source shifts for otherwise equivalent placement, with no derivation of the coupling. The defect deliberately breaks proportionality. No extension of the rotor bound to a quantum test or a turning point.
* [SPECIAL-THEORY-OF-OBJECTIVITY](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY/blob/c9946cb371c8ea8a7d79e251bcbbe72737149b00/proofs/duration.py), local name THEORY-OF-OBJECTIVITY, restricts the relevant duration result to classical point matter. [mass-confusion](https://github.com/clickbytes/mass-confusion/blob/9cdc54145b6ad0dd11b09acd8c9b7e990b848f1f/analysis/scales.py) supplies no matching clock comparator here. [time-will-tell](https://github.com/clickbytes/time-will-tell/blob/20898983deef264bc65042683a1efd1ddfb96b86/questions/Q-0001.md) leaves its initial hypothesis open. No code imports. Two speculative proof filenames in time-matters, proofs/D1-042.md and proofs/D5-013.md, returned Git 128. Use the actual study directory for D5-013.
* Standard [qubit basis and operations](https://ocw.mit.edu/courses/18-435j-quantum-computation-fall-2003/c1095b496b364b56aaa0cbb2d725234a_qc_lec02.pdf) and [spin evolution](https://ocw.mit.edu/courses/8-05-quantum-physics-ii-fall-2013/7c376a3b5b27e5ea586a7e37b85a05d3_MIT8_05F13_Chap_07.pdf) from MIT. The following error model and comparison are local design choices.

Nondimensional ℏ=1, phase radians, frequency radians per model time. Bits 0,1,2,S from most to least significant, occupations 0/1. Diagonal H = Σ aᵢ nᵢ − Σᵢ<ⱼ Jᵢⱼ nᵢ nⱼ. Gaps (1,1.31,1.73,0.7), J01,02,12=(0.057,0.083,0.12), JiS=λ aᵢ aS, λ in {0,1/64,1/16}. Prepare one probe at a time in +X, other probes ground and S excited. Only alternative doubles J0S. Controls standard, source ground, uniform 2H with unchanged time. Also pair 2H with t/2 for all cases. Transport state, Hamiltonian and effects jointly through identity and four XOR maps (retain reference bit, XOR it into every other bit). Separately replace the transported transition with a flip of the probe coordinate from the mapped start. It must differ by >1e−8 in frequency exactly when the probe is the reference.

Run j=0..100 with t=j/100. Compare Rust complex projection to independent Python gap, phase and probability formulas. Norm, coherence, frequency, population, X/Y/Z probability, representation and paired time residuals ≤2e−12 absolute. Archived energy and fitted frequencies within 1e−10. Apply explicit signed-gap checks to both transitions. H and time product invariant is a reparameterization. Doubling H alone at fixed time is a different evolution.

## Restricted observation experiment

For the alternative with excited source use j=0..90, each of seven nonempty probe subsets, and X, Y, Z or XY plus probabilities on separately prepared copies. For each of 7,644 panels minimize maximum absolute discrepancy over a single shared r∈[0.90,1] using standard phases r aᵢ t. All angles here are in [0,1.557] so X=(1+cos θ)/2 and Y=(1−sin θ)/2 decrease and Z=1/2 is constant. Balance extreme signed residuals by bisection. Independently invert admissible probability intervals in Python and test intersection in rate space. Require a feasible reported rate within 2e−12 absolute probability and no feasible better distance by 2e−12. No claim of unique flat optimum.

Bound each reading in either model by ε in {0,0.0001,0.001,0.005,0.01} absolute probability independently. Call separated only for distance >2ε+2e−12. Check all 38,220 decisions independently, label everything else unresolved. Record first separating grid times and totals, never assume separation persists. At zero uncertainty demand separation for nonzero strength and time with a phase-sensitive measurement of probe 0 and a second probe. Require none otherwise, even for zero uncertainty. No shot noise, simultaneous noncommuting measurement or empirical prediction.

## Stop and outputs

Produce bounded Rust CPU executable and tests, explicit disabled model record, Python replay with optional pinned CSV comparison, offline graphics, findings and review. Reject nonfinite or malformed records, changed measurements, extra CLI input and changed source pins. Retain failures and repair implementation only, never alter gates to fit. Stop on unresolved contradiction, disposition or budget. Two build jobs, ≤120 s per command, target sampled tree <2 GiB and ≤600 cumulative writer command seconds, separate reviewer costs. No GPU. Record commands, exits, hashes and sampled RSS. No upstream writes.

## Inputs

LF SHA-256, local scope map after amendment. Foreign labels denote Git blobs at the linked revisions.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
709e764e7033598a25aee46f05596150bcb2397e513b82ccd4ff6372615c8ae7  research/authority.json
1e169814af1ffd62ed6c1d5cc067bac9871cfb08ac491feeed9caac5588cd311  research/reviews/G10.01.md
a104080cf4d5db2f5c48abb8119e4e075f27fe03d5b7d35705a1d91bf7aacb72  research/reviews/G10.03.md
0b9ad9b59cca47d9f3fb170f9bb746bd5a1805911e85e8dd59de201e8cea8b1e  knowledge/models/quantum/Cargo.toml
8ad8a134f64a5f34c9f12460a59347813b4db156bd35b9a42214b1e33b7f0367  knowledge/models/quantum/src/lib.rs
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
0785c0ff4ba8cadabd01362e236f7de366bfa5dbff3300f32b5f9fc5fcd8d706  research/protocols/quantum.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  time-matters/LICENSE
a3818b173562a67bfc5607102a52b75b4a883ac6c1fa22f07b8cb458a1eec9f3  time-matters/src/hrcm/clock_agreement.py
ec437bda60ac948e35c6bd1169bc98125a50e2c9f283b2f59de2b718c613f7ba  time-matters/directions/d5-subsystems/clock-agreement/derivation.md
0f2cabbb197bd2a6f6aed1508a345abdca1c32e5bc2481f4f9bf990647316486  time-matters/directions/d5-subsystems/clock-agreement/protocol.md
df831ee9079c5645dfe4dce7f75434bccbf7a89a24cdd276c3adc0504c8a9b79  time-matters/directions/d5-subsystems/clock-agreement/quantum.csv
373ad7615ed1e5b775024354079f3762e74d6cb06c3b3b18d9d0f0b9a5cdc521  time-matters/proofs/D5-012.md
31ce129d33f5f317efded418d415c7d4ffc054babf4b1ddbdf60240357da4b6c  time-matters/directions/d5-subsystems/clock-agreement/README.md
1779945e64ce948efed47a89a4bf17fdf4614dcbd24f994095b59e6165f91c30  THEORY-OF-OBJECTIVITY/proofs/duration.py
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  THEORY-OF-OBJECTIVITY/LICENSE
41a00aeab078550be62b251919da17b0046abbf1aa53a2d3ec8c3fa78395b0c5  mass-confusion/analysis/scales.py
674dffae907c8a5471887c05fbf162a36329fdf43729c6b2ae743bbb700a924f  time-will-tell/questions/Q-0001.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  time-will-tell/LICENSE
```
