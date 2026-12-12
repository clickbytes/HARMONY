# G03.04 · Oscillation and a two-resistor circuit

## Reservation and question

12 December 2026, 21:07 UTC. Codex (/root), single local writer in HARMONY main. Clean source before preflight `3d82beb3d9799f79bd4f0483f2dcce17647ca994`, tree `7d1f6319ad9d8379a6344d6449fb4e570a9a8b93`, graph 0.2-proposed. Stop at independent review, a blocker or 22:20 UTC. Limit implementation to the two model directories and tests/families plus local scope, evidence, status and handoff. No external actions, claim IDs or held-out H1 evidence.

Can the same evidence workflow expose phase drift in a reversible dynamical system and inconsistent signs in an algebraic one? The [roadmap](../../docs/ROADMAP.md), [controls](../../docs/VALIDATION.md) and [migration](../../docs/MIGRATION.md) already name both cases. Freeze their vocabulary as development examples. G03.06 will decide the H1 comparison design.

## Reuse and scope

- The G03.02 solver assumes nonnegative stocks and signed transfers and the G03.03 coordinator requires a queue or conservative pair. A signed displacement with velocity needs a different state. A steady circuit has no integration clock. Preserve the two prior implementations, explicit input hashes, strict input handling, separate units, replay and error reporting. Implement two small Rust libraries inside the declared model paths. Use a single native comparison runner in tests/families. Keep the two existing lock files and model readers unchanged.
- Inspected [SEED-G mechanical fixture](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/data/graphs/oscillators.json) and [loader](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/src/seed_g/graph.py) at `c0584e7f0e127f667127c2bdbb1712d8582d86e6` read-only. This pin precedes local HEAD `e2963985e8cf8a0b15367b091dbdf57c8767543b`. The graph bytes have SHA-256 `ad814bc9e05a2266974961beabaa3f811e4136c41759444fd8b3a7159ba03f28`. Reuse the identities, roles, units and ideal mechanical assumptions as a static mapping. Its lossless LC correspondence is outside this circuit. Root LICENSE at the pin identifies CC0 1.0. No automatic import, interpretation of strings as laws or approval of G02.06.
- Inspected [AMPERES voltage model](https://github.com/clickbytes/AMPERES/blob/3c70de41f113b75216e6a784890a46d7c20329a7/experiments/R03/I-0053/voltage_model.py) and [I-0013](https://github.com/clickbytes/AMPERES/blob/3c70de41f113b75216e6a784890a46d7c20329a7/experiments/R03/I-0013/RESULT.md) at `3c70de41f113b75216e6a784890a46d7c20329a7` read-only. A fitted, load-dependent model involves additional inputs. Keep its distinction between an observation and inferred resistance. No root license grant found, no code, data or fitted values imported. Neither partner's software was run.
- External references inspected on 12 December. The [harmonic oscillator](https://www.feynmanlectures.caltech.edu/I_21.html) gives the analytical trajectory and component energies. Use the [velocity Verlet recurrence, equation 31](https://manual.gromacs.org/current/reference-manual/algorithms/molecular-dynamics.html#the-velocity-verlet-integrator) with a reused acceleration and independent analytical checks. Follow [series resistors](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel) and [Kirchhoff's rules](https://openstax.org/books/college-physics/pages/21-3-kirchhoffs-rules) for the algebraic case. No external simulator serves as the native implementation. Python runs only the separate checks.

## Fixed controls

1. Synthetic laboratory spring. SI mass 2 kg, stiffness 8 N/m, displacement 0.125 m and zero velocity. Also test 1 kg, 1 N/m, zero displacement and −0.2 m/s. Integrate each over 32 s at 8, 16, 32, 64, 128 and 256 steps/s. Record synchronized x, v, physical energy and continuously unwrapped phase advance. Report force evaluations and output cost. Use phase of (x, −v/ω) relative to time zero. With ω = sqrt(k/m) and θ = ωt the independent solution is x₀ cos θ + v₀ sin θ / ω and v₀ cos θ − ω x₀ sin θ. Use ≥60 decimal digits. Compare every step. Include the exact rest case separately. At rest the phase and relative energy drift are undefined.
2. On each moving example, at 256 steps/s require peak absolute position error ≤ 3e−5 m, velocity error ≤ 6e−5 m/s, unwrapped phase error ≤ 2.5e−4 rad and absolute relative energy drift ≤ 2e−5. For each halving require at least threefold improvement in peak phase and peak relative energy error. Report the signed endpoint drift and the worst excursion separately. Recompute energy from states and unwrapped phase externally. Require agreement of diagnostics within 1e−11 in their reported units. Deliberately reverse a nonzero velocity at one frame. It must preserve energy while failing the phase or velocity check. Also include an exact-energy path with an incorrect clock.
3. Static ideal series circuit with a fixed return node. Use 12 V with R₁ = 2 Ω, R₂ = 4 Ω. Expect 2 A, drops of 4 and 8 V, dissipations of 8 and 16 W and signed source absorption of −24 W. Include reverse polarity, zero drive, swapped resistors and a second case of 5 V, 47 Ω and 68 Ω. Solve the unknown junction using conductances. Independently compare against rational series arithmetic. Validate current consistency, both signed local drops, loop closure, both passive powers and source power. Require absolute error ≤ 2e−12 + 2e−12 times the magnitude of the reference in each SI unit. Reverse current, change a drop, reverse source absorption and swap component labels while preserving totals. Reject each inconsistent state. A self-consistent solution for reversed source polarity must pass.
4. Requests use bounded integer fields with explicit input scales, synthetic provenance, model IDs and dedicated closed schemas. Reject invalid units, sign domains, malformed or duplicate keys, unstable or unsupported step choices, cross-family fields and arbitrary initial circuit solutions. Reject invalid nonfinite state in the library. Preserve exact replay and input hashes. Distinct kernels and operation counts must be visible. No inference of empirical adequacy or general H1 acceptance from either example.
5. Produce native models and fixtures, reproducible execution, independent numerical and implementation review and error-versus-work evidence. Locked offline CPU-only, two Cargo jobs, 120 s and 2 GiB sampled process-tree memory per command. Use the clock, energy and voltage criteria above unchanged and retain failures.

## Frozen inputs

LF SHA-256 after the scoped map amendment. Baseline map digest `b31e37bbcb934fb8b731911a7aeba8e66471207b4242eff42fb3852a744b9fb8`.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
294779f61c907ef02457494851ca2af9a62144849cb8bc49902b7a876429df6a  research/task-state.json
31d1e60b9e7733e4e70ed248be4a1c8f1467182a9f85ac005c678f2d54971bd8  research/authority.json
fce4fd6fe5f6be8a4316572bae132aa406c904610f1ec08293c0f5610afdd91e  research/reviews/G03.02.md
1459c3c337325565b44580971e61eb5835c1ebe7ea669ff350a4dffba9b10bd7  research/reviews/G03.03.md
2b76e13c62a6a26d1aab92c2718ffce11b4600f26cd3b039273b88828cd13100  docs/ROADMAP.md
49453fff84e5a0299c643bb6bbea1817eb4fe74ceb56849e80cf35698dae2794  docs/MIGRATION.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
d007709b51686f82703944f6085f625a5fa75141c670657b5b746a9b95bec6bd  REFERENCES.md
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
c537b3c6d6511e2d644d1f2f304bf6bb064b83f48ef85c38397bd46b1c114fae  crates/harmony-solvers/src/lib.rs
1964561e74fcb22ea6503764db9764f6dd4355543365a44f053bb5b9bca2e9eb  crates/harmony-runtime/src/lib.rs
d5ba7cad5937015bd114895c8583bac5c32381aef7da04dd9d4218a688265c2b  crates/harmony-runtime/src/pair.rs
2e5cf3bae4cb2d6c724792caab0f6343db8aa74bde70899181c7a15e6aa78186  crates/harmony-runtime/src/queue.rs
28a45890f20d2d64a057ab45ff8c738ce40a8de3380ad2f1a301c71e270569f8  tests/events/audit.py
```
