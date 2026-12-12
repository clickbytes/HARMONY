# G06.01 · Can an ideal reaction satisfy its kinetic and thermodynamic constraints?

12 December 2026, 23:12 UTC. HARMONY main `47c399cee4d8d540a758163b122d626f0c29ee82`, tree `12ac01237d150c7a45afa83cf1b448a5a684ba00`. Graph 0.2-proposed. Sole local writer /root. Local lease on knowledge/models/chemistry, knowledge/thermo, tests/chemistry, their evidence and local scope, handoff, status and review files. No partner actions. Read-only technical review by /root/review_numeric and /root/review_baseline. Stop after review, a blocker or 00:50 UTC on 13 December. Two offline Cargo jobs, 120 s and 2 GiB sampled process tree per command. Use the CPU reference only.

## Two manufactured controls

Can two exactly specified elementary reversible reactions obey mass action, preserve the declared inventories and charge, and relax to the equilibrium determined by a compatible ideal standard state? Both are abstract, well mixed and nonliving. No species names, material properties or rate values are inferred about a real substance. Work in a closed 1 m³ solution at 298.15 K and constant pressure, assume zero volume change, a common fixed solvent background, no non-pressure work and an ideal dilute activity convention. No electric potential gradients or activity corrections. All stated inputs are exact by convention. These are engineering fixtures without experimental uncertainties.

| Input | Isomerization P ⇌ Q | Association X⁺ + Y⁻ ⇌ XY |
|---|---|---|
| Forward and reverse rates | 0.15 and 0.05 s⁻¹ from the existing pair | 0.25 m³ mol⁻¹ s⁻¹ and 0.125 s⁻¹, synthetic |
| Composition | Both species contain one X unit | X, Y, and one X plus one Y respectively |
| Molar mass in g/mol | 10, 10 | 10, 20, 30 |
| Signed charge numbers | 0, 0 | +1, −1, 0 |
| Concentrations in mol/m³ | (1−p, p) | (1−p, 1−p, p) |
| Standard equilibrium constant | 3 | 2000 |
| Standard enthalpy change | +RT per mol | −2RT per mol |

The molar masses and enthalpies are illustrative assumptions, unrelated to the rate derivation. Set standard reactant chemical potentials to zero in the chosen reference. Derive standard product potential from −RT ln K°. This constructs compatible examples. It does not independently predict K°. Assume the specified ideal enthalpies at this one temperature. No temperature extrapolation or heat capacity is available. Heat into the solution is ΔᵣH° times signed extent, with the opposite amount entering the bath. Distinguish it from Gibbs energy and the heat of an actual measured reaction.

Use the [SI subset](../../knowledge/constants/README.md) for k_B and N_A and form R = k_B N_A. Take standard concentration c° = 1000 mol/m³. Activity is dimensionless c/c°. The numerical concentration range here is [0,1] mol/m³. The standard state is a reference for the logarithm, outside this simulation range. For strictly positive concentrations check μᵢ = μᵢ° + RT ln aᵢ. At exact absence preserve the logarithmic limit explicitly without an arbitrary concentration floor. Evaluate the mass-action rates at zero. Never turn a missing temperature, unit or species into zero.

## Frozen calculations and controls

1. Use signed integer stoichiometry. Derive inventory, mass and charge checks from the species records. Reject wrong stoichiometry even when a multiple preserves every balance. Reject charge and mass errors, invalid coefficients, inconsistent kinetics and equilibrium, wrong forward order, mismatched standard state, wrong temperature and inadmissible concentrations. Check equilibrium compatibility through the dimensionless ratio k_forward/k_reverse for isomerization and k_forward c°/k_reverse for association, with absolute log residual ≤ 1e−12. A raw ratio in m³/mol cannot replace a dimensionless K°.
2. Run product fractions p = 0, 1/100, …, 1 for both systems, including both pure endpoints and the exact equilibria. Use times 0, 0.001, 0.1, 0.5, 1, 2, 5, 10, 20, 30 and 60 s. Additional boundary controls at one part per million from either endpoint. Inputs are integer ppm and milliseconds, with 0…1,000,000 ppm and 0…60,000 ms accepted. Check every assigned case. Repeat the same executable for identical output bytes. No grid restriction applies to the evolved solution. The analytical association law is restricted to equal X and Y inventories of one mole each. Do not silently project other preparations onto this manifold.
3. Reuse the root CPU exchange law for P and Q. For association integrate dx/dt = −0.25 x² + 0.125 (1−x) for free X concentration x in the stated units using its exact two-root solution. Check analytically against an independently evaluated cross-ratio or matrix exponential with at least 80 decimal digits. Use independent numerical integration of the full stoichiometric system with SciPy DOP853 for a separate subset p = 0, 0.25, 0.5, 0.75, 1, at every assigned time. The ODE comparison must agree with the analytical reference to ≤ 1e−10 mol/m³. No new general ODE solver or package installation.
4. Require maximum absolute concentration error ≤ 1e−12 mol/m³ and each forward, reverse and signed rate error ≤ 1e−12 mol m⁻³ s⁻¹. Require inventories and signed extent within 1e−12 mol, mass within 1e−10 g and charge within 1e−12 mol of elementary charges. Check heat on both sides within 1e−8 J and finite chemical potentials and signed reaction Gibbs energy within 1e−6 J/mol. Validate exact zero limits separately. Require net rate times reaction Gibbs energy ≤ 1e−8 J m⁻³ s⁻¹ for interior states. Confirm the stationary preparations p = 0.75 and p = 0.5 respectively with matching forward and reverse rates and |ΔᵣG| ≤ 1e−8 J/mol. Check monotone approach within 1e−12 mol/m³ without requiring exact equilibration at 60 s.
5. Preserve failed controls, review findings, output hashes and cost. Acceptance is engineering and bounded numerical verification only. No empirical kinetics, unseen chemistry, microscopic explanation, arbitrary reaction network, spatial transport or biological validation.

## Scientific references and reuse

- The IUPAC Gold Book defines [mass action](https://doi.org/10.1351/goldbook.08184), [relative activity](https://doi.org/10.1351/goldbook.A00115) and the [standard equilibrium constant](https://doi.org/10.1351/goldbook.S05915). [OpenStax on enthalpy](https://openstax.org/books/chemistry-2e/pages/5-3-enthalpy) supplies the constant-pressure heat convention. Kinetic and thermodynamic constraints remain separate. The activity convention and ideal dilution are assumptions. No tables of measured species properties are imported.
- [G02.04](../../knowledge/decoders/reference/README.md) keeps the constant sources visible. [G04.03](../../research/uncertainty.md) shows why a conserved stock alone cannot identify composition. [G05.02](../../crates/harmony-coupling/README.md) covers transport, so use a single well-mixed reference here. The [existing pair](../../src/exchange.rs) already provides exact first-order evolution. It cannot evaluate a second-order association, distinguish activity from concentration or check stoichiometric charges. The [G03.02 reference](../network/reference.py) establishes the local independent ODE comparison workflow.
- Read committed blobs only. [AMPERES](https://github.com/clickbytes/AMPERES/blob/3c70de41f113b75216e6a784890a46d7c20329a7/docs/PHYSICS.md) at local HEAD `3c70de41f113b75216e6a784890a46d7c20329a7` separates Gibbs energy, heat and reservoir accounting. Its inspected I-0013 source solves electrical service, with no compatible reaction kernel. Licence unknown. [origins-of-organization](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/docs/SIMULATION_FRAMEWORK.md) at pinned `d70736dcb35847bbc6f27a1c825be9a5d55b1ef1` discusses a well-mixed control. Local HEAD `7eb73aed8ab06aa130589b0d7594865f4e7a761c`. [SEED-G](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/docs/DATA_MODEL.md) at pinned `c0584e7f0e127f667127c2bdbb1712d8582d86e6` distinguishes conditions and derivations. Its graph validator has no reaction evolution role. Local HEAD `e2963985e8cf8a0b15367b091dbdf57c8767543b`. Both have CC0 records. Preserve all partner working changes. No partner code ran, no material was copied and no pin was updated.

## Frozen SHA-256 with LF normalization

Pre-evaluation local state and map, then the adviser blobs at the pins above.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
720d63e13a654e8907c0982a35711a15eab426c3d7b21db03295391b51c9eea9  research/task-state.json
aa1fe2f903e4ea7c1df15eff121c60b983f918c564673387862a68b94a33c663  research/authority.json
80d23b1a02dd01b2065e51262ae857ec957208ef197622774e59e46b35b5af06  research/reviews/G05.02.md
153a65377cb16f98b7c1a700ba30bc5cbaf8c5a8fe1e0e2b28ad9f552fb3f13c  research/reviews/G02.04.md
1e40042cb505aeeb8e5de71af6e13809d4a2775076a284b6d22fc9710a0395cc  research/reviews/G04.03.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec  registry/capabilities.json
046b19bb31162b0ef643706545a5e0ead108fa44bbb7c30fb78ef50e4b48a7d7  registry/source-index.json
42a82a1e52dfd56f68b75b8ecfb7943403be093cc9c8d3de8048b9417c9240bc  tools/constants.py
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
9400bb453a71b9cf4d5bf63b6f3e12a6f7a243ab4f748e8a1a6194a90b0b390e  knowledge/constants/README.md
2859cda016cce2f7653a5a93aec086f699bfdbe16b0f8d80e429297c0e34376b  knowledge/decoders/reference/README.md
042a4bed1558b8eadeefbfa8320afd83038e824fe98de87877e53372eb4ab8e7  knowledge/decoders/reference/src/lib.rs
5484edf8d1c7d554df38a595ceb6f8c4a389cc4b026e6dd44dbfbff41cd40e82  research/uncertainty.md
d48ac6ad6da7093376fc18eb41c1900dfa4e7fa0767e7af26e10e5d286d28608  crates/harmony-observe/src/lib.rs
98c8cd651613142a5f7e011f3e043adcff29e1f2c588cfa3c496b8574c1a9fba  crates/harmony-coupling/src/lib.rs
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
c60e5737b61e532a19dfc5fd6360cb06e333348274c27d5360d0592da90a5d2d  knowledge/scale/reduction-pair/src/lib.rs
83778f4cba652c3c3b3ec6fb978cd7f57c4dd15560e6453c2ec36c2b9fe57329  research/ecosystem/EI-0001/protocol.md
fa5fd8176d73e7c1bbafaaea9aa4311a64233548c2f8ae4ecf82a2cf06fff634  knowledge/models/networks/ramp.json
dc85721491f227542b6bbe9d96f706491498c4333b3e391fc31b41365fe76a1f  tests/network/reference.py
63e793ba49969aeff9403ce02092dc752e6f3b97138dfc645e7931c7bef9f0dd  AMPERES/AGENTS.md
f0aef364cfe498157abd99597a7f0c703a3f212efc102bd538eb1a6574eb967f  AMPERES/docs/PHYSICS.md
69e4ad400ffbe0a546c7dbfdc316caf6c707dd7395966efd8dad85eb3fcffbc5  AMPERES/docs/DYNAMIC_REFERENCE_MODEL_DRAFT.md
24e1fc8287332d09a62b6d91097342d107f446a6572014677a1eff1d48fa4f36  AMPERES/experiments/R03/I-0013/RESULT.md
b95eb8bbdd873e34638231dbfb8ec5325fc380a9bbf1d56a7e94d8edc0a8c014  AMPERES/experiments/R03/I-0013/primary.py
bf17928efdeef1b72d25b8a68d8de18895ea87ca33f3e3607d05bde6fae7f8f0  origins-of-organization/AGENTS.md
569b59a09fa7fd2ef5ccb5f391f0ba1aa2d8b9e062c562aa3206896dee26639e  origins-of-organization/docs/SIMULATION_FRAMEWORK.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  origins-of-organization/LICENSE
3b1bfdd42ca44c3f57bbc5ceafd3a0c3dd3dea30a485cfde579ff69c33cc2df2  SEED-G/AGENTS.md
2b54321f746f7f4323c27809038eb0f96b210e0d5906d856ee51f5fa23bb420d  SEED-G/docs/DATA_MODEL.md
2e2a7455e4476323d883c60755ed5467cf70c80ed1f663f9c1530acfd80520a7  SEED-G/src/seed_g/graph.py
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  SEED-G/LICENSE
```
