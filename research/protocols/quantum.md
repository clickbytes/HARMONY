# G10.01 · What can one spin measurement distinguish?

HARMONY local lease /root, 2026-12-13 UTC from 02:22 through disposition or stop. Scope /root/review_scope, implementation /root/review_baseline, numerics /root/review_numeric. Clean main 69d650a8781bed0f546ed89b31875e1d585feb3f, tree 9af86d335bebf4008c00d088e42e9c429be0f8a0, graph 0.2-proposed. Work in knowledge/models/quantum, tests/quantum, this protocol, local evidence and review, authority, event, progress, iteration and cockpit refresh only. G02.04, G02.06 and G04.03 accepted for engineering. Preserve their pins and all research claims.

## Physical question and premises

For a prepared isolated two-level system with a known, constant effective Hamiltonian, which recorded probabilities distinguish opposite relative signs? Can an evolution conserve norm while its predictions miss the requested precision? Use the conventional [two-state time evolution](https://ocw.mit.edu/courses/6-728-applied-quantum-and-statistical-physics-fall-2006/16029f7c397abce618505381ec3a82dc_twolevel04.pdf) and [spin rotations](https://ocw.mit.edu/courses/8-05-quantum-physics-ii-fall-2013/7c376a3b5b27e5ea586a7e37b85a05d3_MIT8_05F13_Chap_07.pdf) from MIT.

* Complex C² in ordered lab Z basis (|0>, |1>), fixed right-handed axes with Y₀₁ = −i. Dimensionless normalized pure state. Schrödinger evolution with H = ħ ω·σ / 2 and zero identity offset. Expectation ψ†Hψ in J uses the existing exact SI h divided by 2π in binary64. Lab time in s. The three angular rates in rad/s are independent synthetic inputs. No field, magnetic moment, fitted calibration, rest energy or generator supplies them.
* Born probabilities |<a±|ψ>|² for independent, identically prepared ensembles along each lab axis. No sampled counts, successive collapses, entanglement, decoherence, moving clocks, spatial fields, empirical validation or alternative time law. Unknown physical preparation, Hamiltonian and instrument uncertainties stay unknown.
* Frozen axes Z, X and Y at +2π rad/s, (2,3,6) rad/s and zero. Preparations Z±, X±, Y± and iX+. Output at j/16 s, j = 0…32. Fixed-step Cayley integration at 16, 64, 256, 1024 and 4096 steps/s from identity. Compare both columns of U, both amplitudes, all six probabilities and energy. Keep all resolutions. No norm correction, probability clipping or rephasing before comparison.

## Acceptance and stop

1. Compare every frame to a separately implemented analytic exponential at ≥60 decimal digits using Pauli spectral projectors. Check probabilities independently by rotating the initial Bloch vector. Require maximum absolute complex entry or scalar error ≤1e−6 at the finest spacing for U, ψ and probabilities. For each nonzero axis require second-order convergence of peak U error (ratio 14…18 per fourfold refinement). Preserve coarser violations. Require at least one probability failure at 16/s despite passing conservation.
2. At every spacing require max defect ≤2e−11 in ψ†ψ, U†U, det U against 1, each axis sum against one, range excursions and energy expectation against its initial analytic value in units ħ × 1 rad/s. The zero operator must leave U exactly I. Check return under reversed rate and reject malformed states, axes, time or resolution outside the finite interface. Demand repeatable output on the same build.
3. At Z drive X± must agree within 2e−11 on Z for all times, differ by ≥0.99999 on X at zero and Y at 0.25 s at finest spacing. X+ and iX+ agree on every probability within 2e−11 everywhere. Require spinor sign inversion at 1 s and recovery at 2 s within 1e−6 for Z drive at finest spacing. Mutation controls must detect a sign error, a changed readout, a missing frame and a changed energy.
4. CPU only, offline locked Cargo and local Python. Each run ≤120 s, two Cargo jobs, sampled process-tree peak below 2 GiB. Keep hashes, failed attempts, error summaries, replay commands and an inspectable phase example. Stop at failed gate, budget or independent disposition. Repair defects under this protocol with the original failures retained. No upstream change.

## Reuse and LF SHA-256

time-matters d5a13735bbb0a6959e480645c4eba931214e0908 evaluates a two-path overlap and diagonal clock networks using natural units. Reuse its overlap as a limiting case via |cos(πt)|² for X+ on Z. It supplies no three-axis SI integrator. SPECIAL-THEORY-OF-OBJECTIVITY c9946cb371c8ea8a7d79e251bcbbe72737149b00 (local folder retains former name) limits the duration argument to classical point matter. SEED-G c0584e7f0e127f667127c2bdbb1712d8582d86e6 reads inert graphs. The accepted diffusion and oscillator records provide no quantum dynamics. All three inspected LICENSE files are CC0. Read-only inspection, no code transfer. An incomplete local commit-graph warning in the old folder required separating stderr during hashing. Committed file reads succeeded. Use G04.03's distinction between hidden state and readout and G02.04's separate SI accounting.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
9753b832967b81b67844f3852e27b41244c631ed1e32fba6c96d3e9f88d3bc92  research/task-state.json
760761fc6f903e154302d651b109ad7be8ec54dce11c1c06e9d90c3e35888fa8  research/authority.json
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
31b8d1f757b93b4849f909990a5ab00fda4110ac8db22446238bb5fa6c2b5d3e  adapters/seed_g/bridge.py
042a4bed1558b8eadeefbfa8320afd83038e824fe98de87877e53372eb4ab8e7  knowledge/decoders/reference/src/lib.rs
d48ac6ad6da7093376fc18eb41c1900dfa4e7fa0767e7af26e10e5d286d28608  crates/harmony-observe/src/lib.rs
1779945e64ce948efed47a89a4bf17fdf4614dcbd24f994095b59e6165f91c30  THEORY-OF-OBJECTIVITY/proofs/duration.py
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  THEORY-OF-OBJECTIVITY/LICENSE
958b5a2ab3258c56c0a0f55e9d74edd364fa10a734432bf2a8cd92a7cb1c276d  time-matters/src/hrcm/clocks.py
d5891e1806d2b42c403c77e26d88e44c4c6ae1136c213777e5adf3382a26c470  time-matters/src/hrcm/quantum_units.py
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  time-matters/LICENSE
2e2a7455e4476323d883c60755ed5467cf70c80ed1f663f9c1530acfd80520a7  SEED-G/src/seed_g/graph.py
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  SEED-G/LICENSE
```
