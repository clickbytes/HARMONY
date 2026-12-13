# G06.03 · When does zero current mean equilibrium?

13 December 2026, 00:01 UTC. HARMONY main `271ff944ffc58254f5863d4543dd6907948b0604`, tree `63f7249c5a6488e4d96e74553bf02caf7ef705d5`. Graph 0.2-proposed. Sole local writer /root with lease on knowledge/models/electrochemistry, tests/ion_transport, their evidence and local scope, handoff, status and review records. Independent technical review by /root/review_numeric and /root/review_baseline. /root/review_scope checks scope and prerequisite evidence. Stop at reviewed disposition, a blocker or 01:20 UTC. CPU only, two offline Cargo jobs, 120 seconds and 2 GiB sampled process tree per check. No partner actions, downloaded executables or new packages.

## Regime and independent knowledge

Can an ideal electroneutral conductor recover the voltage that stops each permeant ion, distinguish equilibrium from a current-free salt flux, and account for species, charge and electrochemical free energy at both ports?

- [IUPAC electrochemical potential](https://doi.org/10.1351/goldbook.E01945) and [MIT 10.626 lecture 22](https://ocw.mit.edu/courses/10-626-electrochemical-energy-systems-spring-2014/6da79a1d800758dc711655b543c75391_MIT10_626S14_S11lec22.pdf) motivate the potential and dilute Nernst–Planck equation. [COMSOL's formulation](https://doc.comsol.com/6.3/doc/com.comsol.help.chem/chem_ug_chemsptrans.08.257.html) illustrates the independent concentration constraint for electroneutral transport. No COMSOL execution. Derive the potential difference by equating a permeant ion's electrochemical potentials. The [electrode Nernst equation](https://goldbook.iupac.org/terms/view/09068) refers to a different reaction. No redox electrode, standard electrode potential or battery is modeled here.
- Use the [SI subset](../../knowledge/constants/README.md) with R from k_B N_A and F from e N_A. [G06.01](../../knowledge/thermo/README.md) supplies the ideal chemical term. [G06.02](../../knowledge/models/transport/README.md) supplies the positive-right transfer convention and local checks. Its neutral transient solver omits migration. Here the steady profile is solved analytically. Neither kernel alone can establish electrochemical equilibrium.
- Read-only adviser inputs. [AMPERES](https://github.com/clickbytes/AMPERES/blob/3c70de41f113b75216e6a784890a46d7c20329a7/docs/PHYSICS.md) at local HEAD `3c70de41f113b75216e6a784890a46d7c20329a7` requires accounting for reservoirs and terminal work. Its inspected electrical service experiment has no ionic field law. Root license unconfirmed. [MATTER](https://github.com/clickbytes/MATTER/blob/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7/docs/SEMANTICS.md) at local HEAD `4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7` distinguishes the context of a quantity. A fixed countercharge cannot be treated as an unmeasured mobile ion. [origins-of-organization](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/simulations/fipy_backend.py) at pinned `d70736dcb35847bbc6f27a1c825be9a5d55b1ef1`, local HEAD `7eb73aed8ab06aa130589b0d7594865f4e7a761c`, implements diffusion and convection under different units without the migration term required here. The latter two have CC0 records. No partner code ran, no copying and no pin updates.

## Manufactured profiles and ports

All parameters are synthetic and exact by convention. A stationary channel of length L = 0.001 m and area A = 0.0001 m² is maintained for τ = 10 s. Ideal dilution at 298.15 K, zero standard chemical potentials in one common reference, c° = 1000 mol/m³, activity c/c°, charge numbers +1 and −1, constant assigned diffusivities D₊ = 10⁻⁹ and D₋ = 2·10⁻⁹ m²/s for mobile species. No advection, reactions, heat prediction, nonideal correction, transient accumulation or double-layer model. The approximation assumes screening layers are small relative to L. No permittivity or screening data validate it for a real material. The field maintains constant bulk current. Do not separately impose Poisson's equation on pointwise charge neutrality.

There are three explicit electroneutral cases. In a binary electrolyte both ions move with the same local concentration c(x). In a positive or negative single-carrier conductor only that ion moves. A prescribed immobile opposite background of matching density enforces neutrality. These graded backgrounds are part of the assigned cases. They have zero flux by definition and no mobile chemical potential. End values are inside the modeled medium. External reservoirs and a compensating circuit maintain port conditions. No interface partition, electrode reaction or externally supplied work beyond the stated ports is predicted.

Choose cL and cR independently from 0.125, 0.25, 0.5 and 1 mol/m³. The input labels are 125, 250, 500 and 1000 mmol/m³. The potential at the left is 0 or 0.125 V. Define g = ln(cR/cL), δ = cR−cL and β = F(φR−φL)/(RT). Use β = −1, 0, +1 for driven cases. Allow β = −g for a mobile positive ion and β = +g for a mobile negative ion. For the binary case also allow open circuit with β = (D₋−D₊)g/(D₊+D₋). This gives 448 assigned cases. A request to stop an immobile ion or to apply the binary open-circuit condition to a single carrier is unsupported.

Use u = x/L, c(x) = cL + uδ. Write φ(x) = φL + (RT/F)β ln(c(x)/cL)/g for unequal endpoints, with the linear limit for equal endpoints. A mobile ion has μ̃ = RT ln(c/c°) + zFφ. Substitution into J = −D[∂c/∂x + zFc/(RT) ∂φ/∂x] gives constant J = −D M(g + zβ)/L in mol m⁻² s⁻¹, where M = δ/g and M = cL at equality. Report the two opposing contributions as well as the net value. No numerical zero floor. At β = −g/z the mobile ion has identical electrochemical potential at both ends. Test equal potentials separately from algebraic cancellation in the flux.

For each carrier transport N = J A τ mol, signed charge q = zFN in C and current q/τ in A. Count receipts into the column positively, +N at left, −N at right. The corresponding chemical and electrical free-energy entries are signed amount times chemical potential and signed charge times electric potential. Their summed contribution N(μ̃L−μ̃R) is the isothermal free energy dissipated inside the steady channel. Divide by T for entropy production. Work and dissipation use joules. This is a reduced electrochemical free-energy account. It is not a full enthalpy or heat balance.

## Frozen checks and stop rules

1. Use 90-digit independent SI definitions. For each of the 448 cases evaluate potential, concentration and the differential flux at nine equally spaced positions including both endpoints. Check a separate Nernst voltage from the equality condition. Use an independent high-precision quadrature of RT J²/(Dc) along the channel on every distinct profile at left gauge zero, with area and duration, as an energy reference. Account for fixed ions without dividing by zero. No clipping or interpolation.
2. Require concentration error ≤ 10⁻¹³ mol/m³, potential difference and voltage errors ≤ 10⁻¹³ V, chemical and electrochemical potential errors ≤ 10⁻⁸ J/mol, each flux contribution and net error ≤ 10⁻¹⁸ mol m⁻² s⁻¹. Require amount errors and closures ≤ 10⁻²¹ mol, charge errors and closures ≤ 10⁻¹⁵ C, current errors ≤ 10⁻¹⁶ A, each energy component, total electrical and chemical work, dissipation and independent quadrature discrepancies ≤ 10⁻¹⁴ J, entropy errors ≤ 10⁻¹⁶ J/K. Require nonnegative dissipation per mobile species. Gauge shifts may redistribute electrical terms at individual ports. Total work and dissipation must remain invariant within the same limits.
3. Nernst balance must give exactly zero net flux for the selected mobile species without zeroing its nonzero opposing contributions at unequal endpoints. Require exact zero for both species at every declared equilibrium. With unequal concentrations and both carriers mobile, a single-ion stop must leave the other moving. For open circuit with unequal endpoints expect absolute current ≤ 10⁻¹⁶ A, both carriers moving, equal signed amounts within 10⁻²¹ mol and strictly positive total dissipation. Compare binary open-circuit flux against the independent ambipolar coefficient 2D₊D₋/(D₊+D₋). Swap endpoints and reverse the imposed voltage to reverse all through-fluxes. Verify invariant total dissipation.
4. Require byte-identical complete replay from the same executable. Reject incompatible closure, missing port data, changed units, standard state, temperature, ionic sign, activity convention or unsupported transport coefficients. Exercise altered-output checks including energy sign, charge, face contributions and fixed/mobile semantics. Retain the cases where zero current fails to imply equilibrium. The result is engineering and numerical verification of manufactured steady profiles only.

## SHA-256 with LF normalization

Pre-evaluation local state and scope, then the named adviser blobs.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
d932ea33558e877438ff2322e6b5913bf45894b269f22c2ea4035895b23f1e0c  research/task-state.json
0e5f4b4001389e2e16da8d995cd199e0a3790a73a7d24f3a2efe72a4917768b5  research/authority.json
33b9843d8130103ba00b653acdea8a42d0b65671f30c879b02876e572848f538  research/reviews/G06.02.md
38313d3a595d8f9102384dae29eaca075f0e8cf2acc7a4368dfef7299ab255c2  research/reviews/G06.01.md
548b2935e7a8454e14ec897690d956965be4057a87bc0fd1d571a4ee7720d34d  research/benchmarks/diffusion/protocol.md
fc6f928f2f898826bc6481510899841cbbdca2b85e072535da1308f59811fb76  research/evidence/G06.02-supplement/verified.json
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
42a82a1e52dfd56f68b75b8ecfb7943403be093cc9c8d3de8048b9417c9240bc  tools/constants.py
9400bb453a71b9cf4d5bf63b6f3e12a6f7a243ab4f748e8a1a6194a90b0b390e  knowledge/constants/README.md
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
09e7f36251d790e4a66f0e6d44013642f91466b0315f6d715866f4678dfe393a  knowledge/thermo/src/lib.rs
204f5ee4c9ba75642a85842e3c3aa4026dc7b3fb82ab8cc6366098ffaa1333f2  knowledge/thermo/Cargo.toml
4ed9fb254ad452eddbaca29ae81f156261b54d2e665f77bdda270b5798defb84  knowledge/models/chemistry/src/lib.rs
9c4d909d9017ceb49e9f902a16ccbcb85578a616ff963903c39ae661071d56f0  knowledge/models/transport/src/lib.rs
d5b7b7f34483730014762d69bedb81d3dac939e8fe00f7c0a745313aa6fa9d37  tests/reaction_diffusion/oracle.py
679febf7a399f18a22f60da3e0d5a7302c74cefb2b8bc2c08302346b94e2b4db  tests/chemistry/oracle.py
63e793ba49969aeff9403ce02092dc752e6f3b97138dfc645e7931c7bef9f0dd  AMPERES/AGENTS.md
f0aef364cfe498157abd99597a7f0c703a3f212efc102bd538eb1a6574eb967f  AMPERES/docs/PHYSICS.md
de4dcf18d6071dc3b7c633a005f1191cb79d8f941154603f6d8125c8f772f704  AMPERES/docs/REFERENCE_MODEL_DRAFT.md
69e4ad400ffbe0a546c7dbfdc316caf6c707dd7395966efd8dad85eb3fcffbc5  AMPERES/docs/DYNAMIC_REFERENCE_MODEL_DRAFT.md
b95eb8bbdd873e34638231dbfb8ec5325fc380a9bbf1d56a7e94d8edc0a8c014  AMPERES/experiments/R03/I-0013/primary.py
bf17928efdeef1b72d25b8a68d8de18895ea87ca33f3e3607d05bde6fae7f8f0  origins-of-organization/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  origins-of-organization/LICENSE
569b59a09fa7fd2ef5ccb5f391f0ba1aa2d8b9e062c562aa3206896dee26639e  origins-of-organization/docs/SIMULATION_FRAMEWORK.md
3074084f0a8a7979db89c2d6eb35e40f0330d31e62bf030f860163f5e78c9502  origins-of-organization/simulations/fipy_backend.py
d816f976c7363bf5a1db364c57b322d655017588abf79d72ac1b047132f71774  MATTER/AGENTS.md
6f4b446231726798da8bd5668252fd80c2296faa9ac1e60210210bc38520942d  MATTER/docs/SEMANTICS.md
f38d16b2b29a7be8d66a7ccd046ede461295fab9d4582797604f8b6a7e63c7ca  MATTER/REUSE.toml
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  MATTER/LICENSE
```
