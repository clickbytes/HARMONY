# G06.04 · Can molecular motion predict the decay of a density wave?

Frozen 13 December 2026 at 00:17 UTC before molecular evaluation. HARMONY main `b0ccfb365bb982a01ca8b66916f77e1559c54d5b`, tree `0d732b810ec1a12678ed96d2cc9fa010fea9acdd`. Graph 0.2-proposed. Local lease to /root as sole writer on adapters/md, knowledge/closures, research/experiments/R-MD, task evidence, scope, reviews and handoff records. /root/review_scope reviews scope and dependencies. /root/review_numeric and /root/review_baseline independently review numerical results and implementation. Stop on a reviewed outcome, an explicit blocker or 01:45 UTC. CPU only. Two offline Cargo jobs. Each recorded command has a 120 s budget, 2 GiB sampled tree RSS. Each worker has a 60 s deadline. Limit each cohort invocation to twelve trajectories. No hidden retries, seed substitution, manual fit adjustment or use of holdout data to set the coefficient.

## Sources and exclusions

The [G05.04 process boundary](../../../docs/EXTERNAL_SOLVERS.md) supplies the interpreter, NumPy checks, canonical data handling and isolated subprocess pattern. The [G06.02 Rust column](../../../knowledge/models/transport/) supplies a dimensionless first-mode propagator. Neither can integrate a molecular force field. Use [OpenMM 8.6.1](https://pypi.org/project/OpenMM/8.6.1/), its double-precision Reference platform, [LangevinMiddle](https://docs.openmm.org/latest/userguide/theory/04_integrators.html), the built-in [harmonic bond](https://docs.openmm.org/latest/userguide/theory/02_standard_forces.html) and [native units](https://docs.openmm.org/latest/userguide/theory/01_introduction.html). See [reference platform license](https://docs.openmm.org/latest/userguide/library/01_introduction.html) and [seed semantics](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.LangevinMiddleIntegrator.html). Seed equality is tested locally and carries no portability guarantee.

The operator obtained the [Windows CPython 3.14 wheel](https://files.pythonhosted.org/packages/c6/87/96dc1d1af72e8de758ca7fc26d8f0d0482b580c99399a02160da5626b344/openmm-8.6.1-cp314-cp314-win_amd64.whl) separately in scratch storage. PyPI SHA-256 `291e40e9977e4c02c116d91d6dae586a8668135f3dece50a682c47b129b2cc8c`, 13,166,129 bytes. Embedded git revision `b399af4725573963b46d6c1083fdcf7a37615857`, short version 8.6.1 and development suffix in the full version string. No publisher attestation assumed. Before freezing, a disposable import verified version, platform availability and no plugin loads. No trajectories were evaluated. No downloads by HARMONY, package installation, redistribution or partner writes. The operator supplies a local wheel. Verify its complete digest before opening it. Load just the core wrapper and native dependencies in private scratch storage, without extension platforms. Check interpreter and NumPy as in G05.04. A trusted host and installed dependencies are assumed.

Read-only advisers at the revisions below. FRACTALS requires a scoped closure with uncertainty and independent validation. The pinned origins-of-organization FiPy backend consumes a specified diffusivity in other units. AMPERES explicitly excludes molecular dynamics from its coordinate display. A scoped search for Langevin, OpenMM, Lennard-Jones or molecular dynamics in their pinned Markdown, Python and Rust sources found no candidate implementation. No partner material copied or executed. FRACTALS and AMPERES root redistribution terms unconfirmed. The inspected origins-of-organization license is CC0.

- FRACTALS `f59bb59a7b71c535f92929d85f6b4ef9fb8d7293` (local HEAD)
- origins-of-organization `d70736dcb35847bbc6f27a1c825be9a5d55b1ef1` (local HEAD `7eb73aed8ab06aa130589b0d7594865f4e7a761c`)
- AMPERES `3c70de41f113b75216e6a784890a46d7c20329a7` (local HEAD)

## Physical model and independent solution

Synthetic gas of mutually transparent, neutral Gaussian dimers. Two identical 20 Da particles per dimer. A zero-rest-length spring U = κ |r₂−r₁|²/2 with κ = 1000 kJ mol⁻¹ nm⁻². Independent Langevin forces on every Cartesian component with friction γ = 5 ps⁻¹ and bath T = 300 K. No constraints, COM drift removal, solvent interactions, inter-dimer forces, bond breaking, boundaries or periodic images in the force calculation. Use unwrapped coordinates. Put centers at the midpoints of a regular cubic grid, initial bond 0.02 nm along x, all velocities zero. Side L and N define only the initial spacing and periodic observation scale. The standard runs have N = 512 and L = 2 nm. The small runs have N = 64 and L = 1 nm. The population density is 64 dimers/nm³ in both initial volumes. Decreasing N changes sampling. There is no physical periodic-image correction in this force field.

The internal forces cancel in the center of mass. With independent thermal noise the single-axis equilibrium velocity correlation is (RT/M) exp(−γt), M = 40 g/mol in native numerical units, R = k_B N_A/1000 in kJ mol⁻¹ K⁻¹. Use the [SI definitions](../../../knowledge/constants/README.md) with the conventional OpenMM mass conversion. For the correlation method see [Time correlation functions of equilibrium and nonequilibrium Langevin dynamics](https://doi.org/10.1137/19M1255471). Integration gives the exact long-time coefficient D₀ = RT/(Mγ) in nm²/ps, multiplied by 10⁻⁶ for m²/s. Three-dimensional mean squared displacement (MSD) is 6 D₀ h(t), h(t) = t − (1−exp(−γt))/γ. At thermal equilibrium the independent relative coordinate has mean squared length 3 RT/κ. Mean spring energy is 3 RT/2 per dimer. These are mathematical checks. The real-world validity of the potential and the assumed thermostat is outside scope.

## Sampling and coefficient transfer

Four cohorts, twelve nonzero seeds in each. 1–12 train at N = 512, step 0.01 ps. 101–112 use N = 64, step 0.01 ps. 201–212 use N = 512, step 0.005 ps. Reserve 301–312 for N = 512, step 0.01 ps held-out predictions. In every run record at 0, 0.2, 2 and 4 ps from the cold start. After discarding 4 ps of equilibration, observe at 0.2, 2, 4, 8, 10 and 16 ps from the new origin. Hash all sampled positions and velocities and retain per-seed summaries. Estimate kinetic temperature directly from all 6N raw velocity components with their native leapfrog offset. Include the COM motion.

In each nonoverlapping eight-ps window compute D̂ = [MSD(8) − MSD(2)] / 36 with displacement relative to the window start. The difference removes the leading inertial intercept. Average the two estimates within each seed. Use the mean over the twelve training seeds. The uncertainty interval is that mean ± 2.201 sample standard errors across seed means (approximate 95% Student interval with 11 degrees of freedom). It measures sampling only. Report window differences, size and timestep sensitivity separately. No goal of guaranteed coverage. Use no analytic D₀ or held-out data in the point estimator. Freeze the training artifact and Rust forecasts before running the held-out cohort.

## Continuum prediction

The held-out observable is the mean of cos(q Δx) over the three axes and all centers, relative to their positions at the end of warm-up. For independent Gaussian displacements this is the attenuation of any initial density mode by convolution, exp(−q²D₀ h(t)). It can be measured by an initially tagged cloud without estimating a density histogram. Use q = π nm⁻¹, the fundamental of the 2 nm observation period. At 4, 8 and 16 ps compare the long-time diffusion closure with the unreduced inertial prediction and with persistence, the frozen no-transport baseline (unit amplitude). Persistence is a control for withheld mobility. An unknown mobility cannot be assumed zero in an actual simulation.

In the G06.02 sealed Rust column the first cosine on [0,1] has an even periodic extension of period 2. Measure its amplitude ratio r at 2 s by projection of the 64-cell solution at 800 steps/s, once each with the diffusion and static profiles. Their physical coefficients remain unchanged. For that single mode only, apply the semigroup with fractional power r^(D̂ t / 0.02) to match the dimensionless diffusion time. The denominator is (0.01 m²/s)(2 s)/(1 m)² and the numerator uses length 1 nm. Repeat at the two uncertainty limits. No extrapolation to multiple modes, arbitrary fields or MD forces. As a counterexample also calculate the analytic parabolic prediction exp(−(4π)² D̂ t) at t = 0.2 ps. This short-wavelength probe is excluded from supported forecasts.

## Frozen checks and stop rules

- Every cohort must have distinct trajectory digests, exact step counts and the specified seeds. Require a byte-identical fresh replay for each cohort on this host. Compare clock error ≤ 10⁻⁹ ps, explicit spring energy per dimer versus solver ≤ 10⁻¹⁰ kJ/mol and force components ≤ 10⁻¹⁰ kJ mol⁻¹ nm⁻¹. Require zero initial kinetic temperature. Report the warm-up trace. In each cohort at 4 ps require average temperature and spring energy errors ≤ 10% relative, then ≤ 5% over all seven samples from 4 through 20 ps inclusive. These are checks on selected moments only.
- Each training window mean and the fine-step mean must be within 5% of D₀. Training point error ≤ 4%, small-sample mean error ≤ 12%. The training interval must have a positive lower bound and relative half-width ≤ 5%. Report whether it covers D₀ without selecting on coverage. Report every seed, no pooling across settings. Fail closed outside the assigned temperature, composition, friction, coefficient record, geometry and forecast times. Include altered data, invalid batch, wrong wheel and timeout controls.
- For each long-wave time require absolute amplitude error ≤ 0.04 against the held-out mean and smaller than persistence error. Require absolute error ≤ 0.03 between held-out mean and the exact inertial reference, and between held-out mean and the inertial reference for the short probe. For the latter require a parabolic discrepancy > 0.10 from the held-out mean. Require the projected first-mode predictions within 0.00015 of the analytical diffusion exponential for the same estimated coefficient, including interval endpoints, and persistence within 10⁻¹² of unity. Keep a failed transfer as negative evidence. Withhold an unsupported coefficient or prediction.
- This is synthetic numerical verification of a thermostat-controlled closure. No material, liquid, electrode, empirical uncertainty, cross-temperature transfer or general claim follows. Never infer the friction from this same held-out observation.

## Input SHA-256 with LF normalization

Pre-evaluation local state including amended scope, followed by pinned partner blobs.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
aa1a091a6c1c3073c390d76b82e67755ab2bb385d9d17c9cf069619cf4905a86  research/task-state.json
255911a70d0085c8412c72eb3b1ce2c1af63b1983419aa194a02f36e92adadeb  research/authority.json
33b9843d8130103ba00b653acdea8a42d0b65671f30c879b02876e572848f538  research/reviews/G06.02.md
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
9c4d909d9017ceb49e9f902a16ccbcb85578a616ff963903c39ae661071d56f0  knowledge/models/transport/src/lib.rs
d5b7b7f34483730014762d69bedb81d3dac939e8fe00f7c0a745313aa6fa9d37  tests/reaction_diffusion/oracle.py
2a363e4807a4ef757ec63eeae0c3cf1aa97d54b5bd7a9749fbc5f1f5bbb3d0c0  docs/EXTERNAL_SOLVERS.md
e31dd81da732a145c87abcbadf1994c7e72cc6941b06f2a8bf014c1f4565a535  research/reviews/G05.04.md
ab0f5e49e216b329a31570679a3f06e7720ce94aaa6b221e30aaec5cd1e8f3d3  research/evidence/G05.04/verified.json
eab30f58e79642bb31aaa257b61b1d7afd5c094bf722d8ebac21728b8bd14d64  adapters/external/adapter.py
3790b771d00a8afe4c791141218f9a110a3c68914d7ea60d6c1ca2de85810a21  knowledge/models/transport/Cargo.toml
2db3b46b7f790f6212b317796fde18ba343d6dec8b0740eb5688d9a44e0680bc  knowledge/models/transport/src/main.rs
725cf537f0eb579116c4fec3c772f47116e70118f7bddfd0daacaf7df07919c6  sdk/scale_bridge/src/lib.rs
79abee04a715c4cefdc51872069a1f4a06b1f68198e0489fccc82f83d63d3c5f  FRACTALS/AGENTS.md
30a5e7585e0ec62eec9445fdf9d674d8b681a23b5ba8ec87feeda6f75e17bba0  FRACTALS/docs/ENGINE.md
dc683e0ab2e00da884fe0a48237f7efe510b68a502e2b6be01540b0d0c4aa3e5  FRACTALS/docs/BENCHMARKS.md
c4c8d5ff47688c5114a26ac3da7286e4387b615a1145dfbba5ce76394906d5f9  FRACTALS/docs/SCALE_BRIDGES.md
cada4c02d7b8f89bb76b6b75db6f6a2a31d19115b7f8f7761e6a46f32b917245  FRACTALS/tools/validate_graph.py
bf17928efdeef1b72d25b8a68d8de18895ea87ca33f3e3607d05bde6fae7f8f0  origins-of-organization/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  origins-of-organization/LICENSE
569b59a09fa7fd2ef5ccb5f391f0ba1aa2d8b9e062c562aa3206896dee26639e  origins-of-organization/docs/SIMULATION_FRAMEWORK.md
3074084f0a8a7979db89c2d6eb35e40f0330d31e62bf030f860163f5e78c9502  origins-of-organization/simulations/fipy_backend.py
63e793ba49969aeff9403ce02092dc752e6f3b97138dfc645e7931c7bef9f0dd  AMPERES/AGENTS.md
f0aef364cfe498157abd99597a7f0c703a3f212efc102bd538eb1a6574eb967f  AMPERES/docs/PHYSICS.md
de7c868c377a4817cc7d2ac0d46d6625894079764501196fa80155c2919843ac  AMPERES/atlas/data/README.md
```
