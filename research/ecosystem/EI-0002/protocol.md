# EI-0002 · One passive transport law, two domains

13 December 2026 at 00:49 UTC. Freeze before implementation or evaluation. G06.05, graph 0.2-proposed. HARMONY main `b2957ccb20ed4e464e348d13b30fd9bc8c172a72`, tree `6aa0cad4b52eb4ffcb324fe405852a15a4cca494`. Local iteration research:HARMONY/EI-0002 version 1. Sole writer /root leases research/ecosystem/EI-0002, knowledge/packages/transport, local scope, evidence, status, handoff and review records. /root/review_scope reviews scope and dependencies. /root/review_numeric and /root/review_baseline independently review numerical results and implementation. Stop on reviewed disposition, explicit blocker or 02:10 UTC. No partner actions. CPU only, two offline Cargo jobs, 120 s and 2 GiB sampled process tree per check. Preserve failed transfers. No retuning.

## Question

Can the same implementation of passive exchange predict signed transfers, local and total stocks, charge transport and dissipated free energy in both an open-circuit electrolyte slab and a neutral semipermeable compartment? Evaluate the limited statement for two ideal zero-storage interfaces. Do not equate charge balance with equilibrium, infer material properties or generalize an earlier molecular fit.

The [G06.03 reference](../../../knowledge/models/electrochemistry/) independently solves maintained stationary boundary values. Here reservoir concentrations change. Its instantaneous flux at the initial boundaries is comparable. Its cumulative ten-second material transfer cannot be substituted for an integral over evolving boundaries. [G06.04](../../experiments/R-MD/) supplies a counterexample to generic transport closure. A center-of-mass coefficient for a 300 K harmonic dimer gas gives no permeability or ion mobility here. [G05.03](../../experiments/R-H2-H3/) supports explicit eligibility and highlights repeated selection cost. Compile the fixed domain once per run. Its one-second price table and point filter cannot be applied to this system.

### Source inspection

- Read-only local AMPERES HEAD `3c70de41f113b75216e6a784890a46d7c20329a7` asks for transport units and conditions. Its inspected electrical reference gives no calibrated electrolyte or membrane. Use the local G06.03 assignments. Read-only PRISM HEAD `0e1f9429df6359a77e59238c7598cd3512f067af` motivates distinct observables for transfer and net charge. Its example estimator is unrelated to the two-port evolution. Root redistribution terms unconfirmed for both. No code copied.
- [Pinned neutral scenario](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/simulations/pulse-wash/scenario.json), origins-of-organization `d70736dcb35847bbc6f27a1c825be9a5d55b1ef1`, local HEAD `7eb73aed8ab06aa130589b0d7594865f4e7a761c`, inspected CC0. Its geometry, bulk diffusion number, unit conventions and observation clock inform a new synthetic benchmark. The source has through-flow and reflecting walls. Its FiPy backend solves a spatial advection problem. The original source has no such membrane measurement. Neither its flow nor its chemical history is part of this test. Do not run partner code.
- [MIT 10.626 lecture 23](https://ocw.mit.edu/courses/10-626-electrochemical-energy-systems-spring-2014/94d59af721c346ed05c99f6359bf05fb_MIT10_626S14_S11lec23.pdf) and [electroneutral hydrodynamics](https://doi.org/10.1103/PhysRevFluids.4.043701) describe ambipolar diffusion and its limits. [Thin diffusion barriers](https://doc.comsol.com/6.3/doc/com.comsol.help.porous/porous_ug_chemsptrans.08.24.html) and the [Fick resistance derivation](https://www.math.utah.edu/~keener/books/control.pdf#page=53) motivate a passive interface conductance. No COMSOL execution.

## One interaction and two input records

Assign T = 298.15 K, unity partition coefficients, no adsorption, through-flow, solvent transfer, volume change, activity corrections, electric load or reaction. Two mechanically maintained, well-mixed volumes with time-independent conductances and negligible interface storage. The mixing support and heat bath are external. No energy cost is predicted for maintaining these idealizations. Spatial gradients within reservoirs, real layer transients, mixing times, interface partition and osmotic motion are outside the claim.

The two domain records supply area S in m², resistance length ℓ in m, volumes V in m³, two effective diffusivities in m²/s after domain reduction, ion charges z, initial concentrations c in mol/m³ and times in seconds. Construct the exact same two-channel operator in both cases. For each channel G = S D_eff/ℓ (m³/s) and positive-left-to-right rate f = G(cL−cR) (mol/s). The two stocks satisfy dNL/dt = −f and dNR/dt = f. Set the two first-order coefficients G/VL and G/VR and reuse the root Rust exchange implementation directly from the initial state for each time. Exact invariance at equal starting concentrations, t = 0 and zero conductance is permitted. No other domain-dependent time evolution or numerical zero floor.

Report local amounts in mol, concentrations, rates, integrated signed movement in mol, equal and opposite receipts, and signed charge movement z F ΔN in C using F = e N_A from the pinned SI definitions. Total current in A is the sum of z F f. At equal concentrations or zero permeability a zero flux does not always imply the same physical cause. For each channel define the excess isothermal mixing free energy RT Σ N ln(c/c*) with c* the volume-weighted mean. Use the zero-amount limit 0, including an empty pair. Report its decrease in J. This is equivalent to integrating RT f ln(cL/cR) over time. In the electrolyte the electrical contributions cancel in the sum because total current vanishes. No Joule heat or separate calorimetry claim.

### Electrolyte slab

Use one fully dissociated ideal 1:1 salt with identical initial concentrations for both ions on each side. Zero current, local bulk electroneutrality, no fixed backgrounds. D₊ = 10⁻⁹ and D₋ = 2·10⁻⁹ m²/s, S = 10⁻⁴ m², ℓ = 10⁻³ m and levels 125, 250, 500, 1000 mmol/m³ independently on the two sides from G06.03. Set both effective coefficients to 2D₊D₋/(D₊+D₋) by eliminating the gradient of potential at zero current. There is one flux of salt formula units and two ionic flows. Never double the salt amount. The two ions contribute separately to the free energy. Assign additional finite volumes 10 and 30 mL and observation times 0, 10, 3600, 14400, 43200 and 86400 s to cover early and later transfer. Sixteen cases. No empirical meaning for this choice.

### Nonliving compartment

The pinned scenario gives a 10 µm side and depth, 1 µM input scale, 0.1 µm²/s bulk diffusion number and times 0, 10, 15, 20, 30 and 60 s. Use a single 100 µm² face. Take the 1000 µm³ compartment on the left and assign a double-volume bath on the right. Independently prescribe one passive barrier of resistance length 1 µm. For a manufactured control assign its mobile diffusivity the numerical value of the source bulk coefficient, 10⁻¹³ m²/s. The equality is an explicit hypothesis of the test. The second neutral marker is blocked, D_eff = 0 by definition. Mobile endpoints vary independently among 0, 250, 500 and 1000 nmol/L (nM). Place 1000 nM marker on exactly one of the two sides. Thirty-two cases. A concentration of 1 µM is 0.001 mol/m³. The assigned permeability is 10⁻⁷ m/s. No coefficient has been inferred from real transport.

## Frozen checks

Use a single versioned common implementation, record LF source and parameter fingerprints before running the comparisons and require byte-identical repeated suites. Shared code must take no domain indicator once compiled. Check all 48 requests through the same public API and individually through the CLI. Keep the two records and their derivations separate. Reject unsupported enum or numerical parameters, altered inputs, nonzero through-flow, nonideal or externally driven systems, wrong mobile or retained identity, different geometry, the G06.04 dimer coefficient and missing fields. Include opposite directions, equal endpoints, empty mobile stocks and a gradient behind a perfectly blocking interface. Validate coordinated stock and flux changes that preserve a global total as negative controls.

1. For salt use a separate ≥80-digit matrix exponential on amounts. Use independently reduced resistance 1/D_eff = (1/D₊ + 1/D₋)/2. At t = 0 compare each ion flux with all 16 binary G06.03 open-circuit cases at gauge zero. As a failed transfer compare the 12 unequal cases at imposed zero voltage, where the full solution must show a current above 10⁻¹⁰ A in magnitude and unequal ion fluxes. The new implementation must refuse this voltage clamp.
2. For the neutral pair evolve the concentration difference independently by scalar exponential and recover amounts by the volume-weighted mean. Hold the marker unchanged. For both domains integrate the free-energy loss independently at ≥80-digit precision by quadrature in time of RT f ln(cL/cR) for every distinct mobile profile. Use the integrable limit near an initially empty reservoir. No log of zero in the reported state. Also compare with a direct endpoint free-energy difference using a common standard state. Require nonnegative loss and no decrease of cumulative loss beyond the absolute energy tolerance. Require identical positive and negative salt movements, zero net current and zero net charge transfer. Require exactly zero blocked movement and no marker drift.
3. At all six times require the following absolute limits for individual values, local signed receipts and closures. Check net and species values independently. Check the common package and input digests, SI units, ordering, identity, finite outputs and retention semantics. No extrapolation beyond these profiles.

| Quantity | Slab | Compartment |
|---|---:|---:|
| Concentration, mol/m³ | 1e−13 | 1e−16 |
| Stock, local balance and integral, mol | 2e−18 | 2e−31 |
| Signed flow rate, mol/s | 1e−23 | 1e−33 |
| Charge, C | 2e−13 | exact zero |
| Total current, A | exact zero | exact zero |
| Isothermal energy, J | 2e−14 | 2e−27 |

Retain an unsupported transfer as a negative result. Do not equate ideal numerical reuse with validation for a device, solvent or interacting material. Keep any requests for missing inputs local. No changes to the earlier replay index or prior pin sets.

## Input SHA-256 with LF normalization

Pre-evaluation local inputs and scope, then adviser blobs at the revisions above.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
ee76eccc51a1e25f9963546994795580e75195b442d7510e4f2ac5e563ca8654  research/task-state.json
ab917d40239b83bf53b0d01cbf4b5dc4c921c6cfd2d0eee46dd1358f8aa29f6e  research/authority.json
a5da56c8d481053cb8327058d96123bffb5429a7b45d76fc8f197c3f6146a6c5  research/reviews/G06.03.md
e6c60d51f69e1ae1ba0311b4aed3d296dbb15ca308aec5dc9029a9a9d05930a7  research/reviews/G06.04.md
f24eb38726d4185e790f71630a6dea1ab2dfdab610aec4d0492b60b1b0ba9605  research/reviews/G05.03.md
a80bef204f7b0001aa54ebca24d00f0e13faba843f5437b2276539227208d950  research/experiments/R-H2-H3/protocol.md
98a7ae303f55a18338350077435a03c994cfe525f323c3dddab4a5d481248712  research/evidence/G05.03/replay.json
224cc573888ee1f21b517f82fa9eac19634e0b5f4898142443d4830cc672ccf2  research/experiments/R-MD/protocol.md
b346af9df5aaecdf7deea1cce5aa78495c2bafe6ceb08b2f98cac60f95469476  research/evidence/G06.04/audit.json
8ff8f97cd11916afab00933f633e6bc0d6fee584d770658ef35a09d7d11b0479  tests/ion_transport/protocol.md
372ee4e6ed133886f94a763a070de17e21ee1e9b1462a8723556f1367a7efdb3  tests/ion_transport/oracle.py
21298004c5f605cf651ab47fdf6524c5609572dfd6e9cb99ab742b93eabf4cf9  research/evidence/G06.03/audit.json
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
eeddebdb35931d516f1796dcc8a70703431862c6de7ea8c9f4fe42d818b4f1cb  Cargo.toml
823ec5e3dd55133a7499254f7ba413c034d3e4e8e40f8f18eec4d9499b262596  src/lib.rs
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
09e7f36251d790e4a66f0e6d44013642f91466b0315f6d715866f4678dfe393a  knowledge/thermo/src/lib.rs
2586386730e461e62cde9a535f464158a49092cd40d6de81a86a550547523088  knowledge/models/electrochemistry/src/lib.rs
04096c29c5a9e22a9d87348eda97a38e532e4db054ce1b90d1d9858f906fe2fb  knowledge/models/electrochemistry/Cargo.toml
f23cc9508e6b2766771fd005ab9a8aeb3373b581c0c2930dc6dc0d9374c9dbe2  knowledge/closures/dimer.json
9309bb86a2895c58e7da666f85a7af4b482f7a987b4264680405e81cf5a0a7e8  knowledge/closures/src/lib.rs
0805fcc80ce63762ed2079c5cc9e26c94e850ce309e5c73a22b875a8747f6e45  crates/harmony-composer/selection/src/lib.rs
e50550e11be9893b2c851b79ab6c05b1fb1dacf9cf6d74d3338d278dce1f8694  research/replay-index.json
63e793ba49969aeff9403ce02092dc752e6f3b97138dfc645e7931c7bef9f0dd  AMPERES/AGENTS.md
f0aef364cfe498157abd99597a7f0c703a3f212efc102bd538eb1a6574eb967f  AMPERES/docs/PHYSICS.md
de4dcf18d6071dc3b7c633a005f1191cb79d8f941154603f6d8125c8f772f704  AMPERES/docs/REFERENCE_MODEL_DRAFT.md
b95eb8bbdd873e34638231dbfb8ec5325fc380a9bbf1d56a7e94d8edc0a8c014  AMPERES/experiments/R03/I-0013/primary.py
bf17928efdeef1b72d25b8a68d8de18895ea87ca33f3e3607d05bde6fae7f8f0  origins-of-organization/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  origins-of-organization/LICENSE
569b59a09fa7fd2ef5ccb5f391f0ba1aa2d8b9e062c562aa3206896dee26639e  origins-of-organization/docs/SIMULATION_FRAMEWORK.md
3074084f0a8a7979db89c2d6eb35e40f0330d31e62bf030f860163f5e78c9502  origins-of-organization/simulations/fipy_backend.py
12c8243390436e55c6937bb137602bdc63d73ae78e67d5c2513976f7b9a3bd99  origins-of-organization/simulations/pulse-wash/scenario.json
62ef78dfa2acbd76e63ba21c91c18183e2ef1c8394b46b9817815a26b835470c  origins-of-organization/simulations/surface-exchange/scenario.json
fcd841ebc18d4a01ab298dac615a4bfc46306125f49cf61ad880a087068f70ab  origins-of-organization/simulations/pulse-wash/resolution-reference/continuum.py
164c802cec2bd9d696e0cba70e8ba171ea008a0398ae27ecb7a63007e02ae12b  PRISM/AGENTS.md
52f2da1ee1415684739634d9515b0d05482744600b0da09e19176b7b3583c2d4  PRISM/docs/MATHEMATICS.md
89dec177b722affb69feb5edfbaa3b77780b75585a656da19bc2c95a7ae56c15  PRISM/research/R01-qcd/analytic.py
```
