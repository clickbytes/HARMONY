# G10.03 · When can a wrong input survive an energy test?

2026-12-13 UTC. Main d068c858231e7602a8cac4af3d20229217527cb4, tree 220b164e8ff86180900102f2ef9a79d2b14539e5, graph 0.2-proposed. Local lease /root from 02:44 through review or stop. Scope /root/review_scope, implementation /root/review_baseline and mathematical review /root/review_numeric. Work in sdk/generator, research/experiments/R-GENERATOR, local evidence, scope, handoff, review and event records. No default provider change. G10.02 supplies retrospective dependencies. G02.05's resolver stays frozen. G04.03 separates latent state from observations.

## Test to freeze before drawing cases

Can the two reconstructed formulas from G10.02 replace an input to hydrogenic physics without losing accuracy on independent, synthetic interventions? Can changes to the mass conceal errors in the recovered α? Predict the result classes here, publish this protocol and the provider code after review, then use the checkpoint commit ID to draw test values. The hash is a reproducible seed. This is a deterministic stress test, no secrecy claim or prospective natural measurement.

Use the nonrelativistic, pointlike Z=1, infinite nuclear mass approximation. In the rest frame with energy zero at ionization, E_n = −m (α c)²/(2n²) J for n = 1, 2, 4, 8. Bohr radius a₀ = h/(2πmαc) m. See [Fitzpatrick on the Bohr radius and α](https://farside.ph.utexas.edu/teaching/qm/Quantum/node124.html) and the [CODATA energy relation](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf). Use the same reviewed G02.04 Rust hydrogen_j for every energy. No relativistic, finite-mass, spin, hyperfine, radiative, external-field or molecular corrections. The term Bohr radius denotes the length parameter. The ground-state expectation of r is different.

An exact ambiguity exists. For k > 0 substitute (m/k², kα). Every level is unchanged and a₀ acquires a factor k. In dimensionless log ratios to nominal values the energy rows in (log m, log α) are all (1, 2), with null direction (−2, 1). The radius adds (−1, −1). Use the full singular basis with equal Euclidean weights and relative cutoffs 1e−12, 1e−9 and 1e−6. Expect ranks 1 and 2, compare finite perturbations with exact scaling and include controls. This is structural identifiability on the stated domain. No joint covariance or noise model is available for statistical discrimination.

### Frozen providers

Admit only named implementations. All use SI h and c. The first is the ordinary reference and only default. Give each isolated provider only the declared variables. Leave global constants, the production resolver and other decoders untouched. Reuse A and B exactly as audited. Label the positive square root. Charge the proton ratio and α to the archived search when either route uses A. The family of reference baselines has two independent input slots. Adjusted measurements can still be statistically correlated.

| Mode | Inputs at inference | Reconstruction | Risk |
|---|---|---|---|
| direct | m, α | identity | reference |
| spectral | m, R∞ | α = √(2hR∞/(mc)) | R∞ carries the energy scale |
| moment | m, p | α = 1/(A p) | fitted expression |
| pair | m | α = 1/(A √B) | two fitted expressions |
| lookup | m | stored nominal α | exact target copy |
| compensated | R∞ | α from pair, m = 2hR∞/(cα²) | input encodes every energy |

No masked output counts as validation. Specifically, R∞ makes all energies indirect inputs. The alternate basis is a positive control for a change of coordinates. The compensated mode is an intentional leakage control. The fitted expressions and lookup are excluded from physical admission regardless of their score.

### Matched conditions and predictions

Use m, α and p from the pinned G10.02 registry as nominal inputs. Compute internally consistent R∞ = m α² c/(2h) from the decimal inputs, keeping the printed R∞ row for the separate G10.02 rounding test. Freeze one nominal control and 64 interventions. For i=0…63 use SHA-256 of ASCII "HARMONY/G10.03/" + lowercase 40-hex checkpoint + "/" + unpadded decimal i. Split the first six bytes into three unsigned big-endian 16-bit integers. Map each u to q = (−1 if u is odd else 1) × (100 + floor(u/2) mod 901) ppm. These are synthetic coordinates, with no frequency or physical uncertainty interpretation. Write s(q) = 1 + q/10⁶.

* i mod 4 = 0, change only α by s(q₀).
* i mod 4 = 1, change only p by s(q₁).
* i mod 4 = 2, change only m by s(q₂).
* i mod 4 = 3, apply the null direction with k = s(q₀), p unchanged.

Calculate R∞ anew for each case. Each mode gets one reconstruction, four levels and one radius per case, no search or adjustment. Allow at most two binary64 case inputs plus an identical fixed physical kernel. Compare to independent ≥70-digit operations on the synthetic truth and separately on the provider's declared reconstruction. Require maximum relative numerical discrepancy against its own equations ≤2e−14. For a model pass require every relative error against synthetic truth ≤1e−8. Record ties, maximum errors, energy-only and joint scores. No tie-breaking on post-hoc precision. Record raw stream hashes, byte replay, call count, full process cost per mode and archived training burden separately. No speed ranking.

Predict 65/65 joint passes for direct and spectral, 17/65 for moment and 33/65 each for pair, lookup and compensated. Compensated should pass all 65 energy-only checks. A score miss is evidence against the forecast and must be retained. No conclusion that nature varies the parameters independently is warranted.

Require full re-entry to the default after every alternative, rejection of missing or undeclared inputs, refusal of implicit experimental mode, invalid units or magnitude and no reading of target data from manifests. Test changed lineage, hidden fit, incorrect precision, profile confusion, output tampering and missing rows. Stop on failure of numerical or isolation gates and preserve failed attempts. Keep discrepancies against prediction separate from software failures.

### Fixed accounting grammar

A provider description emits m then α as two prefix expressions. Five bits per symbol for {m, α, R, p, h, c, Euler, literal, 1..9, add, sub, mul, div, pow, sqrt}. Binary operators have two arguments, sqrt has one. Each literal has a further 64 bits. Expand repeated subtrees. Count both positive root choices explicitly by the sqrt opcode. Record 64 bits per distinct runtime variable per case. Add 64 bits per distinct historical selection root once to give one explicitly defined partial cost. The fixed symbols h and c still require their shared SI table. Report raw UTF-8 bytes for the pinned inputs, Rust implementation, dependency lock, decoder, protocol, Python tooling and calibration records separately. Cite the prior search effort, precision and missing costs. A six-way profile needs three selection bits, charged once. This code length is specific to this grammar. It is not a minimal description length theorem or an estimate of all search information.

## Operating boundary and stop

Maximum 65 cases per process. Use positive finite binary64 rates and masses, 8.9e−31…9.3e−31 kg for m, 0.0071…0.0075 for α, 2.7…2.9 for p and 1.07e7…1.12e7 m⁻¹ for R∞. Reject out-of-range reconstructed quantities too. These are engineering guards. Only the stated tests have accuracy coverage. Refuse mixed or unknown request shapes and extra CLI options. Nominal build and isolation tests are allowed before drawing the challenge. One CPU reference, two Cargo jobs, 120 s per command and sampled process-tree peak below 2 GiB. Keep costs for all attempts. No change to criteria or seed after testing. No claims of independent empirical evidence or fundamental novelty.

The reviewed [SEED and SEED-G inventory](../../seed-audit/sources.json) pins SEED d52415943c928275dd2272ad2275470bfbcd32da and SEED-G c0584e7f0e127f667127c2bdbb1712d8582d86e6. The SEED-G fixture contains no atomic provider. PRISM 0e1f9429df6359a77e59238c7598cd3512f067af informed the use of dimensionless sensitivities, separate ranks and explicit shared calibration. No license found at its root. Read-only methodology comparison, no code transfer. See the [archived selection](../../seed-audit/README.md) for all historical equations and missing costs.

## LF SHA-256 at reservation

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
53250229684742a418ae4f9105e02424a2a1ec665a57cdc02150f6266b017fe2  research/task-state.json
eeac29937ee132cace006ba5bf3285179afd38ae6bab8c79ce77865d42fe43d0  research/authority.json
bc27a7b55435c6527de9934f81ba4de0a78b6821510c0fd23156f30ad700ab3e  research/seed-audit/sources.json
3c7bfbb092f904e2f373baca892124e88e95923129950c4ecac7d60d5697e9c2  research/seed-audit/account.py
156f77b25858f9a24d1ad83f74a6739e76a0e1e71809252cb922beca61527220  research/evidence/G10.02/audit.json
f684651cacdced70012632c68daa50fd37d2a2feece381382f9af024cdab7484  registry/generator-candidates.json
73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374  registry/models.lock.json
319e84b063ff27871a3092cfd9ad63412a1a2f76495364d2d22e3a487fc15d0f  crates/harmony-registry/src/lib.rs
d48ac6ad6da7093376fc18eb41c1900dfa4e7fa0767e7af26e10e5d286d28608  crates/harmony-observe/src/lib.rs
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
5e9f2b5dbf913b25db178e361ad26bb18f9f40430618097f3a68b794de846b8d  knowledge/constants/codata.json
042a4bed1558b8eadeefbfa8320afd83038e824fe98de87877e53372eb4ab8e7  knowledge/decoders/reference/src/lib.rs
753431a4e0906687aa32d32833ebd0381ef4e7aea720aa8f793a5e49ed1e51c3  knowledge/decoders/reference/Cargo.toml
717c6a1ad0046bf4f750e7d573e8d9ead55f54b7b84306d83938317540f076c0  crates/harmony-knowledge/src/lib.rs
164c802cec2bd9d696e0cba70e8ba171ea008a0398ae27ecb7a63007e02ae12b  PRISM/AGENTS.md
52f2da1ee1415684739634d9515b0d05482744600b0da09e19176b7b3583c2d4  PRISM/docs/MATHEMATICS.md
28b67a1c5b0ac62123159fd9629e5811f901f4666bbb82478dc442084358ce3f  PRISM/docs/RESEARCH_PROTOCOL.md
```
