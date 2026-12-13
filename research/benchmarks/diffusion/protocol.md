# G06.02 · Does a conservative one-dimensional column predict local composition?

12 December 2026, 23:46 UTC. HARMONY main `00f195f98fcb1b1f7580fd0025b2d318b5f8d0d8`, tree `1b2b32952fda0e8580534580a1ef1f8b135bea08`. Graph 0.2-proposed. Sole local writer /root. Local lease on knowledge/models/transport, tests/reaction_diffusion, research/benchmarks/diffusion and their evidence, scope, status, handoff and review records. Independent reviews by /root/review_numeric and /root/review_baseline. /root/review_scope checks scope and dependencies. Stop at reviewed disposition, a blocker or 01:10 UTC on 13 December. CPU only, two offline Cargo jobs, one BLAS thread, 120 seconds and 2 GiB sampled process tree per check. No partner actions, new packages or 2D work.

## Scientific and engineering sources

Use the [NIST FiPy finite-volume description](https://pages.nist.gov/fipy/en/stable/numerical/discret.html) for cell-centered face fluxes and its [1D example](https://pages.nist.gov/fipy/en/stable/generated/examples.diffusion.mesh1D.html) for the explicit diffusion step limit. [Salari and Knupp](https://doi.org/10.2172/759450) describe verification by manufactured solutions. The formulas and limits below are chosen for this test. No FiPy installation or FiPy output is claimed.

Reuse the [existing first-order solution](../../../src/exchange.rs) on cell amounts and the [G06.01 isomer](../../../knowledge/models/chemistry/README.md) for its checked rate definitions. The static reference decoder's 2Dt describes unbounded motion. It supplies no finite-column trajectory. [G05.04](../../../tests/external/README.md) already tested a separate SciPy process before this native implementation. Use the corrected G05.04 digests and live worker at their pinned versions. Its finite-chain solution checks time stepping and indexing but cannot establish spatial convergence. Compare separately with the continuous diffusion equation.

The [FRACTALS](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/SCALE_BRIDGES.md) conservative scale and boundary criteria at local HEAD `f59bb59a7b71c535f92929d85f6b4ef9fb8d7293` informed the cell and stock checks. Root license unknown. [origins-of-organization](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/simulations/fipy_backend.py) at pinned `d70736dcb35847bbc6f27a1c825be9a5d55b1ef1`, local HEAD `7eb73aed8ab06aa130589b0d7594865f4e7a761c`, has CC0 records and a FiPy 2D/3D backend with different units, geometry and dependencies. Retain the G05.04 read-only source inspection. No transfer or execution of partner code.

## Domain and implementation

Use exactly N = 4, 8, 16, 32, 64 equal cells, length 1 m and section 1 m². Let h = 1/N m. Store two neutral solutes P and Q, each 10 g/mol, in mol per cell. Divide by the cell's volume for concentrations. All profiles are synthetic at 298.15 K. No flow, stochastic forcing, concentration dependence of D, measured data or assigned empirical uncertainties. No heat predictions. For a face directed to the right, J = D(c_left − c_right)/h in mol m⁻² s⁻¹. Use the same signed transfer for the two adjacent cells. Use two forward Euler diffusion stages and the half-sum of the start and twice-advanced state. Average the two stages' integrated transfers as well. This second-order method preserves nonnegativity under the Euler step restriction for the sealed profiles. Check both stages, the combined state and the reaction result. Never clip a concentration.

Apply analytical first-order conversion to each cell after its diffusion step, using the native pair. With equal diffusivities and sealed ends, the spatial operator acts on the cell index while the same reaction matrix acts on the species index. They commute, so splitting introduces no additional analytical error for these particular laws. Only the manufactured profile has open ends and it has no reaction. Report cumulative signed face amounts, cumulative reaction extents per cell, species amounts, mass, sampled concentrations and work. A local balance in mol uses initial amount + left face − right face ∓ forward extent. A positive left boundary enters and a positive right boundary leaves.

| Profile | Initial P and Q concentrations in mol/m³ | D in m²/s | kf, kr in s⁻¹ | Boundary |
|---|---|---:|---|---|
| static | cosine, complement | 0 | both 0 | sealed |
| exchange | 0.5, 0.5 | 0 | 0.15, 0.05 | sealed |
| diffusion | cosine, complement | 0.01 | both 0 | sealed |
| coupled | cosine, complement | 0.01 | 0.15, 0.05 | sealed |
| boundary | quadratic at t=0, 0.25 | 0.01 | both 0 | prescribed below |
| stiff | cosine, complement | 0.01 | 1500, 500 | sealed |
| impulse | 1 in cell zero and 0 elsewhere, Q absent | 0.01 | both 0 | sealed |

The cosine is 0.5 + 0.25 cos(πx) with x in metres, averaged exactly over a cell. Its complement gives Q = 1 − P. The fast rates are an artificial 10,000-fold acceleration of the ratio-preserving exchange. This is a numerical stress, outside the two chemistry profiles. Contrast the exact step with one explicit reaction update at Δt = 0.01 s from P = Q = 0.5. The latter must violate positivity despite conserving the total.

Manufacture P(x,t) = 0.5 − 0.2x + 0.05x² + 0.001t in the chosen SI units. Then ∂P/∂t = D ∂²P/∂x². Prescribe constant P flux 0.002 at the left and 0.001 at the right in mol m⁻² s⁻¹, and zero Q flux. Net uptake is 0.002 mol at 2 s. Cell averages use the exact mean of x². Test the separate port amounts, profile and inventory.

## Frozen evaluation

1. Test 20, 100, 200, 400, 800 steps/s across the full matrix of 175 requests. Decline D Δt/h² > 1/2 before stepping. This excludes 20 steps/s on 32 and 64 cells when D is nonzero, exactly ten requests. Also refuse unassigned inputs. Save frames at 0, the first step, 0.1, 0.25, 0.5, 1 and 2 s. Require byte-identical repeat output from one executable.
2. Require finite nonnegative concentrations ≤ 1 mol/m³ at every stage and no lost or double-booked boundary. Local and integrated balances and each species' net extent error must be ≤ 10⁻¹¹ mol. Mass discrepancy ≤ 10⁻¹⁰ g. Require each prescribed face amount within 10⁻¹² mol at all saved times, including internal fluxes for the manufactured case. Require the exact polynomial, static and uniform solutions to 10⁻¹¹ mol/m³.
3. At 80 or more decimal digits compute the continuous cosine solution. Start from the spatial mean 1/2, relaxing to 1/4 at kf+kr when reactive. Multiply the initial deviation by exp(−(Dπ²+kf+kr)t). Contrast with the same expression using 4DN² sin²(π/(2N)) in place of Dπ² for the discrete grid. Compare all dynamic cosine solutions to their discrete reference within 3·10⁻⁷ mol/m³ on all admitted clocks, 10⁻⁸ at ≥100 steps/s and 10⁻⁹ at ≥400 steps/s. Require the same clock-dependent bounds against the live G05.04 external process on its four assigned profiles and six common times. Verify each of its 20 canonical records against the corrected stored hashes. Check the impulse against the full discrete cosine expansion on every grid and clock. Require maximum error ≤ 0.01 mol/m³ at 800 steps/s. Record the coarser counterexamples and do not infer a smooth-profile tolerance for the impulse.
4. Hold grid fixed first. On diffusion and coupled cases compare the maximum discrepancy from the discrete reference over common times at 100, 200, 400 and 800 steps/s. Require ratios of 3.5 to 4.5 on each clock doubling. Next hold the clock at 800 steps/s. For both profiles require continuum errors at 2 s to decrease by a factor of 3.3 to 4.5 on each grid doubling. Compare the same physical four bin averages across every grid at the six common times. At the single threshold 10⁻⁵ mol/m³, require the finest grid to pass both its own cell averages and the four common bins, and at least one coarser grid to fail. Report passes and refusals rather than changing the criterion. No 2D inference.
5. Exercise invalid grids, clocks, unknown profiles, sign reversal, omitted and duplicate transfers, negative concentrations and altered rows. Record all errors, work counts, elapsed process costs, numerical limits and review findings. Use these checks for engineering acceptance only.

## SHA-256 with LF normalization

Pre-evaluation local state and scope, then the previously inspected adviser blobs at the named pins.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
00c52654bc7c4160bca7f58cdd8410dcfa37ab65484a5e86122d4997bc9376cf  research/task-state.json
e2d18020c1f3d22f211dfd312b66eb682e9f3bfe830d55705fe477c724ac8894  research/authority.json
38313d3a595d8f9102384dae29eaca075f0e8cf2acc7a4368dfef7299ab255c2  research/reviews/G06.01.md
e31dd81da732a145c87abcbadf1994c7e72cc6941b06f2a8bf014c1f4565a535  research/reviews/G05.04.md
2a363e4807a4ef757ec63eeae0c3cf1aa97d54b5bd7a9749fbc5f1f5bbb3d0c0  docs/EXTERNAL_SOLVERS.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
eeddebdb35931d516f1796dcc8a70703431862c6de7ea8c9f4fe42d818b4f1cb  Cargo.toml
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
72d035350a244c642a820bdae05bed0f6202805d7861bf77b429f61f4dda0b9c  knowledge/models/chemistry/Cargo.toml
4ed9fb254ad452eddbaca29ae81f156261b54d2e665f77bdda270b5798defb84  knowledge/models/chemistry/src/lib.rs
09e7f36251d790e4a66f0e6d44013642f91466b0315f6d715866f4678dfe393a  knowledge/thermo/src/lib.rs
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
042a4bed1558b8eadeefbfa8320afd83038e824fe98de87877e53372eb4ab8e7  knowledge/decoders/reference/src/lib.rs
eab30f58e79642bb31aaa257b61b1d7afd5c094bf722d8ebac21728b8bd14d64  adapters/external/adapter.py
73ab5530313c85969fe6e3c4c82e9e4470b79e2daa8705fe57f1ff166bcd7298  adapters/external/coupled.json
9638b938bb21f4f13fa7b2cc188c61b93e862e991a67e0e18d0f6a80404fcbaf  tests/external/protocol.md
5b9b5bf30c238cbae49934ba41770dfff12949cc0ff6a5bb2cdd14ec482bed48  tests/external/second-attempt.md
7ff171333c987d2cba14d84e9abaa2458d4f78f9d3e827746c467c5a9cec34e2  tests/external/audit.py
ab0f5e49e216b329a31570679a3f06e7720ce94aaa6b221e30aaec5cd1e8f3d3  research/evidence/G05.04/verified.json
f9c8f07a61c5c0413fd985757306353f718e653faf5eb7dbc0aca15025eefac6  research/evidence/G06.01/audit.json
79abee04a715c4cefdc51872069a1f4a06b1f68198e0489fccc82f83d63d3c5f  FRACTALS/AGENTS.md
30a5e7585e0ec62eec9445fdf9d674d8b681a23b5ba8ec87feeda6f75e17bba0  FRACTALS/docs/ENGINE.md
dc683e0ab2e00da884fe0a48237f7efe510b68a502e2b6be01540b0d0c4aa3e5  FRACTALS/docs/BENCHMARKS.md
c4c8d5ff47688c5114a26ac3da7286e4387b615a1145dfbba5ce76394906d5f9  FRACTALS/docs/SCALE_BRIDGES.md
cada4c02d7b8f89bb76b6b75db6f6a2a31d19115b7f8f7761e6a46f32b917245  FRACTALS/tools/validate_graph.py
bf17928efdeef1b72d25b8a68d8de18895ea87ca33f3e3607d05bde6fae7f8f0  origins-of-organization/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  origins-of-organization/LICENSE
569b59a09fa7fd2ef5ccb5f391f0ba1aa2d8b9e062c562aa3206896dee26639e  origins-of-organization/docs/SIMULATION_FRAMEWORK.md
3074084f0a8a7979db89c2d6eb35e40f0330d31e62bf030f860163f5e78c9502  origins-of-organization/simulations/fipy_backend.py
72f689a52419b15d82daa4f2da3a901b64ac103585f0a8ebded01f60eaef7da8  origins-of-organization/simulations/pulse-wash/requirements.txt
fcd841ebc18d4a01ab298dac615a4bfc46306125f49cf61ad880a087068f70ab  origins-of-organization/simulations/pulse-wash/resolution-reference/continuum.py
```
